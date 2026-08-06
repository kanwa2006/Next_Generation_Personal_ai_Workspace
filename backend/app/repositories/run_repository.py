"""All database access for runs and their append-only event log."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.run import Run, RunEvent


class RunRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, *, user_id: str, goal_text: str, parent_run_id: str | None = None) -> Run:
        run = Run(user_id=user_id, goal_text=goal_text, parent_run_id=parent_run_id)
        self._db.add(run)
        self._db.commit()
        self._db.refresh(run)
        return run

    def get(self, user_id: str, run_id: str) -> Run | None:
        stmt = select(Run).where(Run.user_id == user_id, Run.id == run_id)
        return self._db.scalar(stmt)

    def list_for_user(self, user_id: str, *, limit: int = 20, status: str | None = None) -> list[Run]:
        stmt = select(Run).where(Run.user_id == user_id)
        if status:
            stmt = stmt.where(Run.status == status)
        stmt = stmt.order_by(Run.created_at.desc()).limit(limit)
        return list(self._db.scalars(stmt))

    def save(self, run: Run) -> None:
        self._db.add(run)
        self._db.commit()
        self._db.refresh(run)

    # -- events (append-only; doubles as the SSE replay log) --------------
    def append_event(self, run_id: str, event_type: str, payload: dict) -> RunEvent:
        next_seq = (self._db.scalar(select(func.max(RunEvent.seq)).where(RunEvent.run_id == run_id)) or 0) + 1
        event = RunEvent(run_id=run_id, seq=next_seq, type=event_type, payload=payload)
        self._db.add(event)
        self._db.commit()
        self._db.refresh(event)
        return event

    def events_since(self, run_id: str, from_seq: int = 0) -> list[RunEvent]:
        stmt = (
            select(RunEvent)
            .where(RunEvent.run_id == run_id, RunEvent.seq > from_seq)
            .order_by(RunEvent.seq.asc())
        )
        return list(self._db.scalars(stmt))
