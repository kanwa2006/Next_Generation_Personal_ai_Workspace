"""EXECUTE ⚙ — perform approved actions only. No thinking, no model calls,
no re-planning (ADR-002, ADR-008). If the world changed, report failure —
never improvise."""
from __future__ import annotations

from app.db.base import utcnow_iso
from app.models.plan import Action as ActionRow
from app.ports.connector import Action as ConnectorAction
from app.ports.connector import WorkspaceConnector
from app.repositories.decision_repository import ExecutionRepository
from app.repositories.plan_repository import PlanRepository
from app.models.decision import Execution


class ExecuteStage:
    def __init__(self, connector: WorkspaceConnector, execution_repo: ExecutionRepository, plan_repo: PlanRepository, max_retries: int = 2) -> None:
        self._connector = connector
        self._executions = execution_repo
        self._plans = plan_repo
        self._max_retries = max_retries

    def execute_action(self, user_id: str, action: ActionRow) -> Execution:
        attempt = 1
        while True:
            execution = self._executions.start(action_id=action.id, attempt=attempt)
            result = self._connector.execute(
                user_id, ConnectorAction(id=action.id, kind=action.kind, payload=action.payload)
            )
            if result.status == "done":
                self._executions.finish(
                    execution, status="done", result=result.result,
                    undo_token=result.undo_token,
                    undo_expires_at=result.undo_expires_at.isoformat() if result.undo_expires_at else None,
                    finished_at=utcnow_iso(),
                )
                self._plans.update_action_status(action, "done")
                self._plans.commit()
                return execution

            self._executions.finish(
                execution, status="failed", error_code=result.error_code,
                error_message=result.error_message, finished_at=utcnow_iso(),
            )
            if attempt > self._max_retries:
                self._plans.update_action_status(action, "failed")
                self._plans.commit()
                return execution
            attempt += 1
