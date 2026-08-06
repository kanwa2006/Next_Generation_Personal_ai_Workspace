from __future__ import annotations

from pydantic import BaseModel, Field


class CreateRunRequest(BaseModel):
    goal_text: str = Field(min_length=3, max_length=500)


class CreateRunResponse(BaseModel):
    run_id: str
    status: str
    stage: str
    created_at: str


class ClaimCitationView(BaseModel):
    source_item_id: str
    kind: str
    title: str
    excerpt: str | None


class ClaimView(BaseModel):
    id: str
    seq: int
    text: str
    status: str
    citations: list[ClaimCitationView]


class BriefView(BaseModel):
    executive_summary: str
    key_insights: list[str]
    suggested_priorities: list[str]
    recommendations: list[str]
    open_questions: list[str]
    claims: list[ClaimView]
    assumptions: list[str]
    risks: list[str]
    reading_seconds: int


class RelatedItemView(BaseModel):
    source_item_id: str
    kind: str
    title: str
    excerpt: str | None


class ActionEvidenceView(BaseModel):
    source_item_id: str
    excerpt: str | None


class ActionView(BaseModel):
    id: str
    seq: int
    kind: str
    title: str
    rationale: str
    payload: dict
    reversibility: str
    blast_radius: dict
    confidence: float
    confidence_inputs: dict
    evidence: list[ActionEvidenceView]
    status: str
    suppressed_by: str | None
    # UX hotfix — derived presentation fields, computed from the existing
    # fields above (kind, payload, reversibility, confidence). No new model
    # call, no new persisted data.
    expected_outcome: str
    risk_level: str  # low | medium | high
    suggested_draft: str | None


class ExecutionSummaryView(BaseModel):
    done: int
    rejected: int
    deferred: int
    failed: int
    undone: int
    by_kind: dict[str, int]  # e.g. {"send_email": 1, "create_note": 1} — actions actually done
    memory_updated: bool
    standing_decision_created: bool
    ledger_recorded: int  # number of decisions recorded this run


class RunDetailResponse(BaseModel):
    run_id: str
    goal_text: str
    stage: str
    status: str
    structured_goal: dict | None
    brief: BriefView | None
    related_items: dict[str, list[RelatedItemView]]
    actions: list[ActionView]
    suppressed_notice: str | None
    learn_offer: dict | None
    execution_summary: ExecutionSummaryView | None
    failure_code: str | None
    failure_message: str | None
    created_at: str
    completed_at: str | None


class RunSummary(BaseModel):
    run_id: str
    goal_text: str
    stage: str
    status: str
    created_at: str


class DecisionInput(BaseModel):
    action_id: str
    verdict: str  # approve|reject|modify|defer
    reason_chip: str | None = None
    final_payload: dict | None = None


class RecordDecisionsRequest(BaseModel):
    decisions: list[DecisionInput]


class RecordDecisionsResponse(BaseModel):
    recorded: int
    approved: int
    run_status: str


class ExecuteRequest(BaseModel):
    action_ids: list[str] | None = None


class ExecuteResponse(BaseModel):
    run_id: str
    status: str
    queued: int


class UndoResponse(BaseModel):
    action_id: str
    status: str
    undone_at: str


class CancelResponse(BaseModel):
    status: str
