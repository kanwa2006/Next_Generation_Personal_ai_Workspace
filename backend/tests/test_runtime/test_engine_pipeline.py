"""Full offline run of the pipeline — the whole engine is testable with zero
network via FakeLLMProvider (docs/03 §14, ADR-002)."""
import json

import pytest
from sqlalchemy.orm import sessionmaker

from app.connectors.simulated.connector import SimulatedConnector
from app.core.config import get_settings
from app.repositories.run_repository import RunRepository
from app.repositories.user_repository import UserRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.runtime.engine import RunEngine
from app.runtime.events import EventBus
from tests.fakes import FakeLLMProvider


class _StaticSessionCtx:
    def __init__(self, engine):
        self.engine = engine
        self.SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


@pytest.mark.asyncio
async def test_full_pipeline_reaches_awaiting_approval_offline(engine, db_session):
    user = UserRepository(db_session).create(email="priya@example.com", display_name="Priya", password_hash="x")
    item = WorkspaceRepository(db_session).create_item(
        user_id=user.id, connector="simulated", kind="email", external_id="mail-1",
        title="Re: Q3 commercials", body="I'll get you revised pricing by end of week.",
        participants=[], occurred_at="2026-07-28T09:00:00+00:00", thread_key="t1", meta={},
    )
    db_session.commit()

    interpret_json = json.dumps({
        "intent": "meeting_preparation", "subject_entities": ["Northwind"],
        "deliverables": ["pricing follow-up"], "ambiguities": [],
    })
    plan_json = json.dumps({
        "claims": [{"text": "A commitment is unresolved", "source_item_ids": [item.id]}],
        "actions": [{
            "kind": "send_email", "title": "Send pricing", "rationale": "follow up on commitment",
            "payload": {"to": ["ravi@example.com"], "subject": "Pricing"}, "source_item_ids": [item.id],
        }],
        "assumptions": [], "risks": [],
    })
    provider = FakeLLMProvider({"Goal:": interpret_json, "context_items": plan_json})

    session_ctx = _StaticSessionCtx(engine)
    connector = SimulatedConnector(label="Demo Workspace")
    settings = get_settings()
    events = EventBus()
    run_engine = RunEngine(session_ctx=session_ctx, provider_manager=provider, connector=connector, event_bus=events, settings=settings)

    run = RunRepository(db_session).create(user_id=user.id, goal_text="Prepare for the Northwind review")
    db_session.commit()

    await run_engine.run_pipeline(run.id, user.id, run.goal_text)

    # The engine commits through its own session; this session's identity
    # map is otherwise unaware of those changes (same DB, stale cache).
    db_session.expire_all()
    updated = RunRepository(db_session).get(user.id, run.id)
    assert updated.status == "awaiting_approval"
    assert updated.stage == "await_approval"

    events_logged = [e.type for e in RunRepository(db_session).events_since(run.id, 0)]
    assert "plan.ready" in events_logged
    assert "evidence.found" in events_logged


@pytest.mark.asyncio
async def test_decisions_then_execute_then_undo_full_cycle(engine, db_session):
    user = UserRepository(db_session).create(email="dev@example.com", display_name="Dev", password_hash="x")
    item = WorkspaceRepository(db_session).create_item(
        user_id=user.id, connector="simulated", kind="email", external_id="mail-1",
        title="Re: Q3 commercials", body="I'll get you revised pricing by end of week.",
        participants=[], occurred_at="2026-07-28T09:00:00+00:00", thread_key="t1", meta={},
    )
    db_session.commit()

    interpret_json = json.dumps({"intent": "x", "subject_entities": [], "deliverables": [], "ambiguities": []})
    plan_json = json.dumps({
        "claims": [{"text": "claim", "source_item_ids": [item.id]}],
        "actions": [{
            "kind": "send_email", "title": "Send pricing", "rationale": "follow up",
            "payload": {"to": ["ravi@example.com"], "subject": "Pricing"}, "source_item_ids": [item.id],
        }],
        "assumptions": [], "risks": [],
    })
    provider = FakeLLMProvider({"Goal:": interpret_json, "context_items": plan_json})

    session_ctx = _StaticSessionCtx(engine)
    connector = SimulatedConnector(label="Demo Workspace")
    settings = get_settings()
    run_engine = RunEngine(session_ctx=session_ctx, provider_manager=provider, connector=connector, event_bus=EventBus(), settings=settings)

    run = RunRepository(db_session).create(user_id=user.id, goal_text="Prepare for the Northwind review")
    db_session.commit()
    await run_engine.run_pipeline(run.id, user.id, run.goal_text)
    db_session.expire_all()

    from app.repositories.plan_repository import PlanRepository
    actions = PlanRepository(db_session).actions_for_run(run.id)
    assert len(actions) == 1
    action = actions[0]

    result = run_engine.record_decisions(run.id, user.id, [{"action_id": action.id, "verdict": "approve"}])
    assert result["approved"] == 1
    db_session.expire_all()

    await run_engine.execute_approved(run.id, user.id, None)
    db_session.expire_all()

    updated_run = RunRepository(db_session).get(user.id, run.id)
    assert updated_run.status == "done"

    from app.repositories.decision_repository import ExecutionRepository
    execution = ExecutionRepository(db_session).latest_for_action(action.id)
    assert execution.status == "done"
    assert execution.verification == "verified"
    assert execution.undo_token is not None

    run_engine.undo(run.id, user.id, action.id)
    db_session.expire_all()
    execution_after = ExecutionRepository(db_session).latest_for_action(action.id)
    assert execution_after.status == "undone"


@pytest.mark.asyncio
async def test_execute_with_no_action_ids_only_runs_approved_actions(engine, db_session):
    """Regression test: execute(action_ids=None) must mean "everything
    approved" (docs/06 §4), not "every action in the run" — a rejected action
    reaching the Executor is exactly the approval-violation tripwire (ADR-007)."""
    user = UserRepository(db_session).create(email="mix@example.com", display_name="Mix", password_hash="x")
    item = WorkspaceRepository(db_session).create_item(
        user_id=user.id, connector="simulated", kind="email", external_id="mail-1",
        title="Re: Q3 commercials", body="I'll get you revised pricing by end of week.",
        participants=[], occurred_at="2026-07-28T09:00:00+00:00", thread_key="t1", meta={},
    )
    db_session.commit()

    interpret_json = json.dumps({"intent": "x", "subject_entities": [], "deliverables": [], "ambiguities": []})
    plan_json = json.dumps({
        "claims": [{"text": "claim", "source_item_ids": [item.id]}],
        "actions": [
            {"kind": "send_email", "title": "Send pricing", "rationale": "follow up",
             "payload": {"to": ["ravi@example.com"], "subject": "Pricing"}, "source_item_ids": [item.id]},
            {"kind": "update_event", "title": "Move sync", "rationale": "too late",
             "payload": {"title": "Evening Sync", "start_hour": 18}, "source_item_ids": [item.id]},
        ],
        "assumptions": [], "risks": [],
    })
    provider = FakeLLMProvider({"Goal:": interpret_json, "context_items": plan_json})

    session_ctx = _StaticSessionCtx(engine)
    connector = SimulatedConnector(label="Demo Workspace")
    settings = get_settings()
    run_engine = RunEngine(session_ctx=session_ctx, provider_manager=provider, connector=connector, event_bus=EventBus(), settings=settings)

    run = RunRepository(db_session).create(user_id=user.id, goal_text="Prepare for the review")
    db_session.commit()
    await run_engine.run_pipeline(run.id, user.id, run.goal_text)
    db_session.expire_all()

    from app.repositories.plan_repository import PlanRepository
    actions = PlanRepository(db_session).actions_for_run(run.id)
    assert len(actions) == 2
    approve_id = actions[0].id
    reject_id = actions[1].id

    run_engine.record_decisions(run.id, user.id, [
        {"action_id": approve_id, "verdict": "approve"},
        {"action_id": reject_id, "verdict": "reject"},
    ])
    db_session.expire_all()

    # Must not raise NotApprovedError for the rejected action.
    await run_engine.execute_approved(run.id, user.id, None)
    db_session.expire_all()

    approved_action = PlanRepository(db_session).get_action(run.id, approve_id)
    rejected_action = PlanRepository(db_session).get_action(run.id, reject_id)
    assert approved_action.status == "done"
    assert rejected_action.status == "rejected"  # untouched by execution


@pytest.mark.asyncio
async def test_sequential_decision_calls_do_not_strand_an_earlier_approval(engine, db_session):
    """Regression test: the Action Deck submits one decision per card, as a
    separate POST /decisions call each time — not one batch. record_decisions
    used a per-call `approved` counter to decide whether to auto-close the
    run, so approve(action A) followed by a separate reject(action B) closed
    the run out from under the already-approved A, permanently hiding the
    Execute button for it."""
    user = UserRepository(db_session).create(email="seq@example.com", display_name="Seq", password_hash="x")
    item = WorkspaceRepository(db_session).create_item(
        user_id=user.id, connector="simulated", kind="email", external_id="mail-1",
        title="Re: Q3 commercials", body="I'll get you revised pricing by end of week.",
        participants=[], occurred_at="2026-07-28T09:00:00+00:00", thread_key="t1", meta={},
    )
    db_session.commit()

    interpret_json = json.dumps({"intent": "x", "subject_entities": [], "deliverables": [], "ambiguities": []})
    plan_json = json.dumps({
        "claims": [{"text": "claim", "source_item_ids": [item.id]}],
        "actions": [
            {"kind": "send_email", "title": "Send pricing", "rationale": "follow up",
             "payload": {"to": ["ravi@example.com"], "subject": "Pricing"}, "source_item_ids": [item.id]},
            {"kind": "create_note", "title": "Prep note", "rationale": "context",
             "payload": {"title": "Notes"}, "source_item_ids": [item.id]},
        ],
        "assumptions": [], "risks": [],
    })
    provider = FakeLLMProvider({"Goal:": interpret_json, "context_items": plan_json})

    session_ctx = _StaticSessionCtx(engine)
    connector = SimulatedConnector(label="Demo Workspace")
    settings = get_settings()
    run_engine = RunEngine(session_ctx=session_ctx, provider_manager=provider, connector=connector, event_bus=EventBus(), settings=settings)

    run = RunRepository(db_session).create(user_id=user.id, goal_text="Prepare for the review")
    db_session.commit()
    await run_engine.run_pipeline(run.id, user.id, run.goal_text)
    db_session.expire_all()

    from app.repositories.plan_repository import PlanRepository
    actions = PlanRepository(db_session).actions_for_run(run.id)
    approve_id, reject_id = actions[0].id, actions[1].id

    # Two SEPARATE calls, as the real frontend makes them.
    run_engine.record_decisions(run.id, user.id, [{"action_id": approve_id, "verdict": "approve"}])
    db_session.expire_all()
    result = run_engine.record_decisions(run.id, user.id, [{"action_id": reject_id, "verdict": "reject"}])
    db_session.expire_all()

    assert result["run_status"] != "closed"
    updated_run = RunRepository(db_session).get(user.id, run.id)
    assert updated_run.status in ("awaiting_approval", "degraded")

    # The earlier approval must still be executable.
    await run_engine.execute_approved(run.id, user.id, None)
    db_session.expire_all()
    approved_action = PlanRepository(db_session).get_action(run.id, approve_id)
    assert approved_action.status == "done"
