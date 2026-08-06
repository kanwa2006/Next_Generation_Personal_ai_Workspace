"""All database access for the read-only Ledger view (docs/06 §6)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.decision import Decision, Execution
from app.models.plan import Action
from app.models.run import Run


class LedgerRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_for_user(self, user_id: str, *, limit: int = 20) -> list[tuple[Decision, Action, Run]]:
        stmt = (
            select(Decision, Action, Run)
            .join(Action, Action.id == Decision.action_id)
            .join(Run, Run.id == Decision.run_id)
            .where(Run.user_id == user_id)
            .order_by(Decision.decided_at.desc())
            .limit(limit)
        )
        return list(self._db.execute(stmt).all())

    def latest_execution_for_action(self, action_id: str) -> Execution | None:
        stmt = (
            select(Execution)
            .where(Execution.action_id == action_id)
            .order_by(Execution.started_at.desc())
            .limit(1)
        )
        return self._db.scalar(stmt)
