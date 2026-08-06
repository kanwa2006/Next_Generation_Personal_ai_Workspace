from __future__ import annotations

from pydantic import BaseModel


class AttentionItem(BaseModel):
    id: str
    severity: str
    statement: str
    entity_ids: list[str]
    suggested_goal: str


class InFlightRun(BaseModel):
    run_id: str
    goal_text: str
    stage: str


class RecentRun(BaseModel):
    run_id: str
    goal_text: str
    completed_at: str | None
    approved: int
    rejected: int


class WorkspaceSummary(BaseModel):
    greeting_name: str
    attention: list[AttentionItem]
    in_flight: list[InFlightRun]
    recent: list[RecentRun]
    source_counts: dict[str, int]


class SourceItemResponse(BaseModel):
    id: str
    kind: str
    title: str
    body: str | None
    participants: list[dict]
    occurred_at: str
    thread_key: str | None
