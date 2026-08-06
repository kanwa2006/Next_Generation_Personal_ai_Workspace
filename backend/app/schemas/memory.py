from __future__ import annotations

from pydantic import BaseModel


class StandingDecisionResponse(BaseModel):
    id: str
    statement: str
    applies_to_kind: str
    effect: str
    source_run_id: str | None
    evidence_count: int
    created_at: str


class MemoryResponse(BaseModel):
    id: str
    kind: str
    statement: str
    source_run_id: str | None
    confidence: float
    created_at: str


class MemoryListResponse(BaseModel):
    standing_decisions: list[StandingDecisionResponse]
    learned: list[MemoryResponse]


class AcceptStandingDecisionRequest(BaseModel):
    offer_id: str
    accept: bool
