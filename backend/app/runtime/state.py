"""RunState — the shared object every stage reads and returns (docs/04 §5).
Persisted after every stage via the Run row; a crashed run is resumable and a
completed run is fully reconstructible for the Ledger."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from app.runtime.io_models import DraftPlan, StructuredGoal


class Stage(str, Enum):
    INTERPRET = "interpret"
    RETRIEVE = "retrieve"
    PLAN = "plan"
    GROUND = "ground"
    AWAIT_APPROVAL = "await_approval"
    EXECUTE = "executing"
    VERIFY = "verify"
    LEARN = "learn"
    DONE = "done"
    CLOSED = "closed"
    FAILED = "failed"
    DEGRADED = "degraded"


class RunStatus(str, Enum):
    RUNNING = "running"
    AWAITING_APPROVAL = "awaiting_approval"
    EXECUTING = "executing"
    DONE = "done"
    CLOSED = "closed"
    FAILED = "failed"
    DEGRADED = "degraded"


@dataclass
class ContextItem:
    source_item_id: str
    kind: str
    title: str
    excerpt: str
    score: float
    occurred_at: str


@dataclass
class ContextBundle:
    items: list[ContextItem] = field(default_factory=list)
    standing_decisions: list[dict] = field(default_factory=list)
    source_counts: dict[str, int] = field(default_factory=dict)


@dataclass
class StageDiagnostic:
    stage: str
    duration_ms: float
    model: str | None = None
    key_index: int | None = None
    retries: int = 0
    detail: dict = field(default_factory=dict)


@dataclass
class RunState:
    run_id: str
    user_id: str
    goal_text: str
    stage: Stage = Stage.INTERPRET
    status: RunStatus = RunStatus.RUNNING
    structured_goal: StructuredGoal | None = None
    context: ContextBundle | None = None
    draft_plan: DraftPlan | None = None
    diagnostics: list[StageDiagnostic] = field(default_factory=list)
    failure_code: str | None = None
    failure_message: str | None = None
