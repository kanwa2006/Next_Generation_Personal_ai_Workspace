from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.memory import AcceptStandingDecisionRequest, MemoryListResponse, MemoryResponse, StandingDecisionResponse
from app.services.memory_service import MemoryService

router = APIRouter(prefix="/memory", tags=["memory"])


def _to_response(all_data: dict) -> MemoryListResponse:
    return MemoryListResponse(
        standing_decisions=[
            StandingDecisionResponse(
                id=sd.id, statement=sd.statement, applies_to_kind=sd.applies_to_kind,
                effect=sd.effect, source_run_id=sd.source_run_id,
                evidence_count=sd.evidence_count, created_at=sd.created_at,
            )
            for sd in all_data["standing_decisions"]
        ],
        learned=[
            MemoryResponse(
                id=m.id, kind=m.kind, statement=m.statement,
                source_run_id=m.source_run_id, confidence=m.confidence, created_at=m.created_at,
            )
            for m in all_data["learned"]
        ],
    )


@router.get("", response_model=MemoryListResponse)
async def list_memory(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> MemoryListResponse:
    return _to_response(MemoryService(db).list_all(user.id))


@router.delete("/{memory_id}", status_code=204)
async def delete_memory(memory_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> None:
    MemoryService(db).delete_memory(user.id, memory_id)


@router.get("/standing-decisions", response_model=list[StandingDecisionResponse])
async def list_standing_decisions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    data = MemoryService(db).list_all(user.id)
    return _to_response(data).standing_decisions


@router.post("/standing-decisions", status_code=201)
async def respond_to_standing_decision_offer(
    body: AcceptStandingDecisionRequest,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    created = MemoryService(db).respond_to_offer(user.id, body.offer_id, body.accept)
    if created is None:
        response.status_code = 204
        return None
    return StandingDecisionResponse(
        id=created["id"], statement=created["statement"], applies_to_kind=created["applies_to_kind"],
        effect=created["effect"], source_run_id=created["source_run_id"],
        evidence_count=created["evidence_count"], created_at=created["created_at"],
    )


@router.delete("/standing-decisions/{standing_decision_id}", status_code=204)
async def revoke_standing_decision(
    standing_decision_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> None:
    MemoryService(db).revoke_standing_decision(user.id, standing_decision_id)
