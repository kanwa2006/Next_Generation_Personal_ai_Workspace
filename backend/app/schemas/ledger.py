from __future__ import annotations

from pydantic import BaseModel


class LedgerExecutionView(BaseModel):
    status: str
    verification: str | None
    undo_available_until: str | None


class LedgerEvidenceView(BaseModel):
    kind: str
    title: str
    excerpt: str | None


class LedgerItem(BaseModel):
    decision_id: str
    run_id: str
    goal_text: str
    action_title: str
    verdict: str
    decided_at: str
    execution: LedgerExecutionView | None
    evidence_snapshot: list[LedgerEvidenceView]


class LedgerPage(BaseModel):
    items: list[LedgerItem]
    next_cursor: str | None
