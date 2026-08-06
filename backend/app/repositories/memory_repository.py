"""All database access for memory and standing decisions (ADR-005)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memory import Memory, StandingDecision


class MemoryRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_active(self, user_id: str) -> list[Memory]:
        stmt = select(Memory).where(Memory.user_id == user_id, Memory.revoked_at.is_(None))
        return list(self._db.scalars(stmt))

    def upsert(self, *, user_id: str, kind: str, key: str, statement: str, payload: dict | None, source_run_id: str | None, confidence: float) -> Memory:
        stmt = select(Memory).where(Memory.user_id == user_id, Memory.kind == kind, Memory.key == key)
        existing = self._db.scalar(stmt)
        if existing:
            existing.statement = statement
            existing.payload = payload
            existing.confidence = confidence
            existing.revoked_at = None
            self._db.add(existing)
            self._db.commit()
            return existing
        memory = Memory(
            user_id=user_id, kind=kind, key=key, statement=statement,
            payload=payload, source_run_id=source_run_id, confidence=confidence,
        )
        self._db.add(memory)
        self._db.commit()
        self._db.refresh(memory)
        return memory

    def revoke(self, user_id: str, memory_id: str, revoked_at: str) -> bool:
        stmt = select(Memory).where(Memory.user_id == user_id, Memory.id == memory_id)
        row = self._db.scalar(stmt)
        if row is None:
            return False
        row.revoked_at = revoked_at
        self._db.add(row)
        self._db.commit()
        return True


class StandingDecisionRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_active(self, user_id: str) -> list[StandingDecision]:
        stmt = select(StandingDecision).where(
            StandingDecision.user_id == user_id, StandingDecision.revoked_at.is_(None)
        )
        return list(self._db.scalars(stmt))

    def active_for_kind(self, user_id: str, kind: str) -> list[StandingDecision]:
        stmt = select(StandingDecision).where(
            StandingDecision.user_id == user_id,
            StandingDecision.revoked_at.is_(None),
            StandingDecision.applies_to_kind.in_([kind, "*"]),
        )
        return list(self._db.scalars(stmt))

    def create(self, **fields) -> StandingDecision:
        row = StandingDecision(**fields)
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return row

    def get(self, user_id: str, standing_decision_id: str) -> StandingDecision | None:
        stmt = select(StandingDecision).where(
            StandingDecision.user_id == user_id, StandingDecision.id == standing_decision_id
        )
        return self._db.scalar(stmt)

    def revoke(self, user_id: str, standing_decision_id: str, revoked_at: str) -> bool:
        row = self.get(user_id, standing_decision_id)
        if row is None:
            return False
        row.revoked_at = revoked_at
        self._db.add(row)
        self._db.commit()
        return True
