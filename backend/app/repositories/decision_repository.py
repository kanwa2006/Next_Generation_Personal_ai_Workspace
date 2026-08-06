"""All database access for decisions and executions — both append-only (ADR-007, ADR-008).
No update/delete method exists here by design."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.decision import Decision, Execution


class DecisionRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def record(self, **fields) -> Decision:
        decision = Decision(**fields)
        self._db.add(decision)
        self._db.commit()
        self._db.refresh(decision)
        return decision

    def latest_for_action(self, action_id: str) -> Decision | None:
        stmt = (
            select(Decision)
            .where(Decision.action_id == action_id)
            .order_by(Decision.decided_at.desc())
            .limit(1)
        )
        return self._db.scalar(stmt)

    def for_run(self, run_id: str) -> list[Decision]:
        stmt = select(Decision).where(Decision.run_id == run_id)
        return list(self._db.scalars(stmt))

    def recent_decisions_for_kind(self, user_id: str, action_kind: str, limit: int = 5):
        """Used by the LEARN stage's deterministic pattern detection (ADR-005).
        Returns (Decision, Action) pairs, newest first."""
        from app.models.plan import Action
        from app.models.run import Run

        stmt = (
            select(Decision, Action)
            .join(Action, Action.id == Decision.action_id)
            .join(Run, Run.id == Action.run_id)
            .where(Run.user_id == user_id, Action.kind == action_kind)
            .order_by(Decision.decided_at.desc())
            .limit(limit)
        )
        return list(self._db.execute(stmt).all())


class ExecutionRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def start(self, *, action_id: str, attempt: int) -> Execution:
        execution = Execution(action_id=action_id, attempt=attempt, status="running")
        self._db.add(execution)
        self._db.commit()
        self._db.refresh(execution)
        return execution

    def finish(self, execution: Execution, **fields) -> None:
        for k, v in fields.items():
            setattr(execution, k, v)
        self._db.add(execution)
        self._db.commit()

    def latest_for_action(self, action_id: str) -> Execution | None:
        stmt = (
            select(Execution)
            .where(Execution.action_id == action_id)
            .order_by(Execution.started_at.desc())
            .limit(1)
        )
        return self._db.scalar(stmt)

    def get_by_undo_token(self, undo_token: str) -> Execution | None:
        stmt = select(Execution).where(Execution.undo_token == undo_token)
        return self._db.scalar(stmt)
