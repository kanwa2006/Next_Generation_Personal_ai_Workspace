"""Memory + Standing Decision business logic (ADR-005). Deletion/revocation is
hard, immediate, and unconfirmed — memory the user cannot delete is surveillance."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.run import Run
from app.repositories.memory_repository import MemoryRepository, StandingDecisionRepository
from app.repositories.run_repository import RunRepository


class MemoryService:
    def __init__(self, db: Session) -> None:
        self._db = db
        self._memories = MemoryRepository(db)
        self._standing = StandingDecisionRepository(db)
        self._runs = RunRepository(db)

    def list_all(self, user_id: str) -> dict:
        return {
            "standing_decisions": self._standing.list_active(user_id),
            "learned": self._memories.list_active(user_id),
        }

    def delete_memory(self, user_id: str, memory_id: str) -> None:
        ok = self._memories.revoke(user_id, memory_id, datetime.now(timezone.utc).isoformat())
        if not ok:
            raise NotFoundError()

    def revoke_standing_decision(self, user_id: str, standing_decision_id: str) -> None:
        ok = self._standing.revoke(user_id, standing_decision_id, datetime.now(timezone.utc).isoformat())
        if not ok:
            raise NotFoundError()

    def respond_to_offer(self, user_id: str, offer_id: str, accept: bool) -> dict | None:
        """offer_id is the id of the run that produced the pending offer."""
        run = self._runs.get(user_id, offer_id)
        if run is None or not run.learn_offer:
            raise NotFoundError("That suggestion is no longer available.")

        offer = run.learn_offer
        run.learn_offer = None
        self._runs.save(run)

        if not accept:
            return None

        return self._standing.create(
            user_id=user_id,
            statement=offer["statement"],
            applies_to_kind=offer["applies_to_kind"],
            condition=offer["condition"],
            effect=offer["effect"],
            source_run_id=run.id,
            evidence_count=offer.get("evidence_count", 2),
        ).__dict__
