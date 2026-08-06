"""All database access for the Brief (claims/citations) and the Action Deck."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.plan import Action, ActionEvidence, Claim, ClaimCitation


class PlanRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def add_claim(self, *, run_id: str, seq: int, text: str, status: str) -> Claim:
        claim = Claim(run_id=run_id, seq=seq, text=text, status=status)
        self._db.add(claim)
        self._db.flush()
        return claim

    def add_claim_citation(self, claim_id: str, source_item_id: str, excerpt: str | None) -> None:
        self._db.add(ClaimCitation(claim_id=claim_id, source_item_id=source_item_id, excerpt=excerpt))

    def add_action(self, **fields) -> Action:
        action = Action(**fields)
        self._db.add(action)
        self._db.flush()
        return action

    def add_action_evidence(self, action_id: str, source_item_id: str, excerpt: str | None) -> None:
        self._db.add(ActionEvidence(action_id=action_id, source_item_id=source_item_id, excerpt=excerpt))

    def claims_for_run(self, run_id: str) -> list[Claim]:
        stmt = select(Claim).where(Claim.run_id == run_id).order_by(Claim.seq.asc())
        return list(self._db.scalars(stmt))

    def citations_for_claim(self, claim_id: str) -> list[ClaimCitation]:
        stmt = select(ClaimCitation).where(ClaimCitation.claim_id == claim_id)
        return list(self._db.scalars(stmt))

    def actions_for_run(self, run_id: str) -> list[Action]:
        stmt = select(Action).where(Action.run_id == run_id).order_by(Action.seq.asc())
        return list(self._db.scalars(stmt))

    def evidence_for_action(self, action_id: str) -> list[ActionEvidence]:
        stmt = select(ActionEvidence).where(ActionEvidence.action_id == action_id)
        return list(self._db.scalars(stmt))

    def get_action(self, run_id: str, action_id: str) -> Action | None:
        stmt = select(Action).where(Action.run_id == run_id, Action.id == action_id)
        return self._db.scalar(stmt)

    def update_action_status(self, action: Action, status: str) -> None:
        action.status = status
        self._db.add(action)

    def commit(self) -> None:
        self._db.commit()
