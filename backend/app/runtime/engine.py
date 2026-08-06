"""The goal engine orchestrator (docs/04). Coordinates the eight stages;
performs no reasoning itself. Owns its own DB session per background task,
independent of any request's session lifecycle."""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.core.config import Settings
from app.core.errors import CannotCancelError, DecisionTooLateError, NotApprovedError, NotFoundError, NotReversibleError, UndoExpiredError, ValidationAppError
from app.core.logging import get_logger, log_event
from app.db.session import SessionContext
from app.ports.connector import WorkspaceConnector
from app.providers.manager import ProviderManager
from app.repositories.decision_repository import DecisionRepository, ExecutionRepository
from app.repositories.memory_repository import StandingDecisionRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.run_repository import RunRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.runtime.events import EventBus
from app.runtime.stages.execute import ExecuteStage
from app.runtime.stages.ground import GroundStage
from app.runtime.stages.interpret import InterpretStage
from app.runtime.stages.learn import LearnStage
from app.runtime.stages.plan import PlanStage
from app.runtime.stages.retrieve import RetrieveStage
from app.runtime.stages.verify import VerifyStage
from app.runtime.state import RunState, Stage

logger = get_logger("praxis.runtime.engine")

_APPROVED_VERDICTS = {"approve", "modify"}
_STATUS_BY_VERDICT = {"approve": "approved", "modify": "approved", "reject": "rejected", "defer": "deferred"}


class RunEngine:
    def __init__(
        self,
        session_ctx: SessionContext,
        provider_manager: ProviderManager,
        connector: WorkspaceConnector,
        event_bus: EventBus,
        settings: Settings,
    ) -> None:
        self._session_ctx = session_ctx
        self._provider = provider_manager
        self._connector = connector
        self._events = event_bus
        self._settings = settings

    async def _emit(self, run_repo: RunRepository, run_id: str, event_type: str, payload: dict) -> None:
        run_repo.append_event(run_id, event_type, payload)
        await self._events.publish(run_id, event_type, payload)

    # -- the synchronous half: INTERPRET -> RETRIEVE -> PLAN -> GROUND ----
    async def run_pipeline(self, run_id: str, user_id: str, goal_text: str) -> None:
        db = self._session_ctx.SessionLocal()
        try:
            run_repo = RunRepository(db)
            workspace_repo = WorkspaceRepository(db)
            standing_repo = StandingDecisionRepository(db)
            plan_repo = PlanRepository(db)

            state = RunState(run_id=run_id, user_id=user_id, goal_text=goal_text)

            await self._emit(run_repo, run_id, "stage.started", {"stage": "interpret", "label": "Reading your goal"})
            state = await InterpretStage(self._provider).run(state)
            await self._emit(run_repo, run_id, "stage.completed", {"stage": "interpret"})

            await self._emit(run_repo, run_id, "stage.started", {"stage": "retrieve", "label": "Gathering context from your workspace"})
            state = await RetrieveStage(workspace_repo, standing_repo, self._settings).run(state)
            for item in state.context.items:  # type: ignore[union-attr]
                await self._emit(run_repo, run_id, "evidence.found", {"item_id": item.source_item_id, "kind": item.kind, "title": item.title})
            await self._emit(run_repo, run_id, "stage.completed", {"stage": "retrieve", "summary": state.context.source_counts})  # type: ignore[union-attr]

            await self._emit(run_repo, run_id, "stage.started", {"stage": "plan", "label": "Building a plan"})
            state = await PlanStage(self._provider, self._connector).run(state)
            await self._emit(run_repo, run_id, "stage.completed", {"stage": "plan"})

            await self._emit(run_repo, run_id, "stage.started", {"stage": "ground", "label": "Checking every claim against its source"})
            was_degraded = state.stage == Stage.DEGRADED
            state = await GroundStage(plan_repo, self._connector, self._settings).run(state)
            await self._emit(run_repo, run_id, "stage.completed", {"stage": "ground"})

            run = run_repo.get(user_id, run_id)
            assert run is not None

            if state.stage == Stage.FAILED:
                run.stage = "failed"
                run.status = "failed"
                run.failure_code = state.failure_code
                run.failure_message = state.failure_message
                run.completed_at = datetime.now(timezone.utc).isoformat()
                run_repo.save(run)
                await self._emit(run_repo, run_id, "run.failed", {"code": state.failure_code, "message": state.failure_message})
                return

            run.structured_goal = state.structured_goal.model_dump() if state.structured_goal else None
            run.context_summary = {
                "source_counts": state.context.source_counts,  # type: ignore[union-attr]
                "item_ids": [i.source_item_id for i in state.context.items],  # type: ignore[union-attr]
            }
            claims = plan_repo.claims_for_run(run_id)
            run.brief_summary = " ".join(c.text for c in claims)
            if state.draft_plan is not None:
                run.brief_sections = {
                    "executive_summary": state.draft_plan.executive_summary,
                    "key_insights": state.draft_plan.key_insights,
                    "suggested_priorities": state.draft_plan.suggested_priorities,
                    "recommendations": state.draft_plan.recommendations,
                    "open_questions": state.draft_plan.open_questions,
                    "risks": state.draft_plan.risks,
                }
            run.stage = "await_approval"
            run.status = "degraded" if was_degraded else "awaiting_approval"
            run_repo.save(run)

            if was_degraded:
                await self._emit(run_repo, run_id, "run.degraded", {"reason": "The planner was unavailable — showing gathered context only."})
            await self._emit(run_repo, run_id, "plan.ready", {"run_id": run_id})

        except Exception as exc:  # noqa: BLE001 — the pipeline must never crash silently
            log_event(logger, logging.ERROR, "run pipeline crashed", run_id=run_id, error=str(exc))
            try:
                run = RunRepository(db).get(user_id, run_id)
                if run is not None:
                    run.status = "failed"
                    run.stage = "failed"
                    run.failure_code = "INTERNAL_ERROR"
                    run.failure_message = "Praxis hit an unexpected error while building your plan."
                    RunRepository(db).save(run)
                    await self._events.publish(run_id, "run.failed", {"code": "INTERNAL_ERROR", "message": run.failure_message})
            except Exception:  # noqa: BLE001
                pass
        finally:
            db.close()

    # -- decisions ---------------------------------------------------------
    def record_decisions(self, run_id: str, user_id: str, decisions: list[dict]) -> dict:
        db = self._session_ctx.SessionLocal()
        try:
            run_repo = RunRepository(db)
            plan_repo = PlanRepository(db)
            decision_repo = DecisionRepository(db)
            workspace_repo = WorkspaceRepository(db)

            run = run_repo.get(user_id, run_id)
            if run is None:
                raise NotFoundError()
            if run.status not in ("awaiting_approval", "degraded"):
                raise DecisionTooLateError()

            approved = 0
            for d in decisions:
                action = plan_repo.get_action(run_id, d["action_id"])
                if action is None:
                    raise NotFoundError()
                if action.status not in ("proposed",):
                    raise DecisionTooLateError()
                if d["verdict"] == "modify" and not d.get("final_payload"):
                    raise ValidationAppError("An edited action needs its new content.")

                evidence = plan_repo.evidence_for_action(action.id)
                snapshot = []
                for e in evidence:
                    source = workspace_repo.get_item(user_id, e.source_item_id)
                    snapshot.append({
                        "kind": source.kind if source else "unknown",
                        "title": source.title if source else e.source_item_id,
                        "excerpt": e.excerpt,
                    })

                decision_repo.record(
                    action_id=action.id, run_id=run_id, verdict=d["verdict"],
                    reason_chip=d.get("reason_chip"),
                    original_payload=action.payload if d["verdict"] == "modify" else None,
                    final_payload=d.get("final_payload"),
                    evidence_snapshot=snapshot,
                )
                if d["verdict"] == "modify":
                    action.payload = d["final_payload"]
                new_status = _STATUS_BY_VERDICT[d["verdict"]]
                plan_repo.update_action_status(action, new_status)
                if d["verdict"] in _APPROVED_VERDICTS:
                    approved += 1
            plan_repo.commit()

            all_actions = plan_repo.actions_for_run(run_id)
            all_decided = all(a.status in ("approved", "rejected", "deferred") for a in all_actions)
            any_approved_overall = any(a.status == "approved" for a in all_actions)
            # `approved` above counts only THIS call's verdicts — the Action
            # Deck submits one decision per card, so a prior call may already
            # have approved a different action. Checking all_actions' actual
            # persisted status (not the local counter) is what prevents an
            # already-approved action from being silently stranded by a
            # later, separate reject call closing the whole run out from
            # under it.
            if all_decided and not any_approved_overall:
                run.status = "closed"
                run.stage = "closed"
                run.completed_at = datetime.now(timezone.utc).isoformat()
                run_repo.save(run)

            return {"recorded": len(decisions), "approved": approved, "run_status": run.status}
        finally:
            db.close()

    # -- execution -----------------------------------------------------------
    async def execute_approved(self, run_id: str, user_id: str, action_ids: list[str] | None) -> None:
        db = self._session_ctx.SessionLocal()
        try:
            run_repo = RunRepository(db)
            plan_repo = PlanRepository(db)
            exec_repo = ExecutionRepository(db)
            decision_repo = DecisionRepository(db)
            standing_repo = StandingDecisionRepository(db)

            run = run_repo.get(user_id, run_id)
            if run is None:
                raise NotFoundError()

            all_actions = plan_repo.actions_for_run(run_id)
            if action_ids is None:
                # "omit to execute everything approved" (docs/06 §4) — NOT every
                # action in the run. A rejected/deferred action must never reach
                # the tripwire below just because the caller executed in bulk.
                targets = [a for a in all_actions if a.status == "approved"]
            else:
                targets = [a for a in all_actions if a.id in action_ids]

            for action in targets:
                decision = decision_repo.latest_for_action(action.id)
                if decision is None or decision.verdict not in _APPROVED_VERDICTS:
                    # Tripwire: reaching this means a bug in the core promise of
                    # the product (ADR-007) — logged loudly, not just returned.
                    log_event(
                        logger, logging.ERROR,
                        "approval violation tripwire: execute attempted on an unapproved action",
                        run_id=run_id, action_id=action.id,
                    )
                    raise NotApprovedError()

            run.status = "executing"
            run.stage = "executing"
            run_repo.save(run)
            await self._events.publish(run_id, "stage.started", {"stage": "execute", "label": "Executing approved actions"})

            executor = ExecuteStage(self._connector, exec_repo, plan_repo)
            verifier = VerifyStage(exec_repo)

            for action in targets:
                await self._events.publish(run_id, "action.status", {"action_id": action.id, "status": "running"})
                execution = executor.execute_action(user_id, action)
                verification = verifier.verify(execution)
                await self._events.publish(run_id, "action.status", {
                    "action_id": action.id, "status": execution.status, "verification": verification,
                })
                run_repo.append_event(run_id, "action.status", {"action_id": action.id, "status": execution.status})

            await self._run_learn(db, user_id, run_id, all_actions)

            run = run_repo.get(user_id, run_id)
            assert run is not None
            run.status = "done"
            run.stage = "done"
            run.completed_at = datetime.now(timezone.utc).isoformat()
            run_repo.save(run)
            await self._events.publish(run_id, "run.completed", {"run_id": run_id})
            run_repo.append_event(run_id, "run.completed", {"run_id": run_id})
        finally:
            db.close()

    async def _run_learn(self, db, user_id: str, run_id: str, all_actions: list) -> None:
        decided_kinds = {a.kind for a in all_actions if a.status in ("approved", "rejected")}
        learner = LearnStage(
            DecisionRepository(db), StandingDecisionRepository(db), RunRepository(db),
            self._provider, self._settings,
        )
        await learner.maybe_offer(user_id, run_id, decided_kinds)

    async def learn_from_closed_run(self, run_id: str, user_id: str) -> None:
        """A run can close without ever being executed — every action
        rejected, nothing approved. LEARN's pattern detection ("the same
        verdict on the same kind, twice") is exactly the reject case, so it
        must still get a chance to run here, not only after execute_approved."""
        db = self._session_ctx.SessionLocal()
        try:
            all_actions = PlanRepository(db).actions_for_run(run_id)
            await self._run_learn(db, user_id, run_id, all_actions)
        finally:
            db.close()

    # -- cancel / undo ---------------------------------------------------
    def cancel(self, run_id: str, user_id: str) -> None:
        db = self._session_ctx.SessionLocal()
        try:
            run_repo = RunRepository(db)
            run = run_repo.get(user_id, run_id)
            if run is None:
                raise NotFoundError()
            if run.status not in ("running", "awaiting_approval", "degraded"):
                raise CannotCancelError()
            run.status = "closed"
            run.stage = "closed"
            run.completed_at = datetime.now(timezone.utc).isoformat()
            run_repo.save(run)
        finally:
            db.close()

    def undo(self, run_id: str, user_id: str, action_id: str) -> None:
        db = self._session_ctx.SessionLocal()
        try:
            plan_repo = PlanRepository(db)
            exec_repo = ExecutionRepository(db)
            action = plan_repo.get_action(run_id, action_id)
            if action is None:
                raise NotFoundError()
            execution = exec_repo.latest_for_action(action_id)
            if execution is None or not execution.undo_token:
                raise NotReversibleError()
            if execution.undo_expires_at and datetime.fromisoformat(execution.undo_expires_at) < datetime.now(timezone.utc):
                raise UndoExpiredError()
            self._connector.undo(user_id, execution.undo_token)
            exec_repo.finish(execution, status="undone")
            plan_repo.update_action_status(action, "undone")
            plan_repo.commit()
        finally:
            db.close()
