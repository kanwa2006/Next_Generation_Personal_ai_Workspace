"""Read-only ledger business logic. No write/update/delete path exists here
by design (docs/06 §6) — the Ledger's value is that it cannot be edited."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.repositories.ledger_repository import LedgerRepository


class LedgerService:
    def __init__(self, db: Session) -> None:
        self._repo = LedgerRepository(db)

    def list_for_user(self, user_id: str, *, limit: int = 20) -> list[dict]:
        rows = []
        for decision, action, run in self._repo.list_for_user(user_id, limit=limit):
            execution = self._repo.latest_execution_for_action(action.id)
            rows.append({
                "decision_id": decision.id,
                "run_id": run.id,
                "goal_text": run.goal_text,
                "action_title": action.title,
                "verdict": decision.verdict,
                "decided_at": decision.decided_at,
                "execution": {
                    "status": execution.status,
                    "verification": execution.verification,
                    "undo_available_until": execution.undo_expires_at,
                } if execution else None,
                "evidence_snapshot": decision.evidence_snapshot or [],
            })
        return rows
