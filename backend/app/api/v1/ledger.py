from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.ledger import LedgerEvidenceView, LedgerExecutionView, LedgerItem, LedgerPage
from app.services.ledger_service import LedgerService

router = APIRouter(prefix="/ledger", tags=["ledger"])


@router.get("", response_model=LedgerPage)
async def list_ledger(
    limit: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> LedgerPage:
    rows = LedgerService(db).list_for_user(user.id, limit=min(limit, 100))
    items = [
        LedgerItem(
            decision_id=r["decision_id"], run_id=r["run_id"], goal_text=r["goal_text"],
            action_title=r["action_title"], verdict=r["verdict"], decided_at=r["decided_at"],
            execution=LedgerExecutionView(**r["execution"]) if r["execution"] else None,
            evidence_snapshot=[LedgerEvidenceView(**e) for e in r["evidence_snapshot"]],
        )
        for r in rows
    ]
    return LedgerPage(items=items, next_cursor=None)
