"""Read-side composition for the Run API — assembling the Brief/Action Deck
view from the underlying rows. Mutations (decide/execute/cancel/undo) belong
to the runtime engine (app/runtime/engine.py); this service only reads.

UX hotfix: derives presentation-only fields (expected outcome, risk level,
related-item grouping, execution summary) purely from data the runtime
already produces — no new model calls, no new runtime stages."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import NotFoundError
from app.models.run import Run
from app.repositories.memory_repository import StandingDecisionRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.run_repository import RunRepository
from app.repositories.workspace_repository import WorkspaceRepository

_DECIDED_STATUSES = {"approved", "rejected", "deferred", "done", "failed", "undone"}
_TERMINAL_EXECUTION_STATUSES = {"done", "rejected", "deferred", "failed", "undone"}

_OUTCOME_TEMPLATES = {
    "send_email": "An email will be sent to {to}.",
    "create_event": "A new calendar event, “{title}”, will be created.",
    "update_event": "The event “{title}” will be updated.",
    "share_document": "The document will be shared with {to}.",
    "create_note": "A new note, “{title}”, will be created.",
    "create_task": "A new task, “{title}”, will be created.",
    "delete_thread": "The thread will be permanently archived. This cannot be undone.",
}


def _expected_outcome(kind: str, payload: dict) -> str:
    template = _OUTCOME_TEMPLATES.get(kind, "This action will be performed.")
    to = payload.get("to")
    to_str = ", ".join(to) if isinstance(to, list) and to else "the recipient"
    title = payload.get("title") or payload.get("subject") or "Untitled"
    try:
        return template.format(to=to_str, title=title)
    except Exception:  # noqa: BLE001 — a formatting mismatch must never break the response
        return "This action will be performed."


def _risk_level(reversibility: str, confidence: float, confidence_floor: float) -> str:
    if reversibility == "irreversible":
        return "high"
    if confidence < confidence_floor:
        return "medium"
    return "low"


def _suggested_draft(payload: dict) -> str | None:
    body = payload.get("body")
    if isinstance(body, str) and body.strip():
        return body
    return None


class RunService:
    def __init__(self, db: Session) -> None:
        self._runs = RunRepository(db)
        self._plans = PlanRepository(db)
        self._workspace = WorkspaceRepository(db)
        self._standing = StandingDecisionRepository(db)
        self._settings = get_settings()

    def create_run(self, user_id: str, goal_text: str) -> Run:
        return self._runs.create(user_id=user_id, goal_text=goal_text)

    def list_runs(self, user_id: str, limit: int = 20) -> list[Run]:
        return self._runs.list_for_user(user_id, limit=limit)

    def get_run_detail(self, user_id: str, run_id: str) -> dict:
        run = self._runs.get(user_id, run_id)
        if run is None:
            raise NotFoundError()

        claims = self._plans.claims_for_run(run_id)
        claim_views = []
        related_by_kind: dict[str, dict[str, dict]] = {}  # kind -> source_item_id -> view (deduped)

        def _remember_related(source_item_id: str, excerpt: str | None) -> dict:
            source = self._workspace.get_item(user_id, source_item_id)
            kind = source.kind if source else "unknown"
            title = source.title if source else source_item_id
            related_by_kind.setdefault(kind, {})[source_item_id] = {
                "source_item_id": source_item_id, "kind": kind, "title": title, "excerpt": excerpt,
            }
            return {"source_item_id": source_item_id, "kind": kind, "title": title, "excerpt": excerpt}

        for c in claims:
            citations = self._plans.citations_for_claim(c.id)
            citation_views = [_remember_related(cit.source_item_id, cit.excerpt) for cit in citations]
            claim_views.append({"id": c.id, "seq": c.seq, "text": c.text, "status": c.status, "citations": citation_views})

        actions = self._plans.actions_for_run(run_id)
        action_views = []
        suppressed_notice = None
        by_kind_done: dict[str, int] = {}
        execution_counts = {"done": 0, "rejected": 0, "deferred": 0, "failed": 0, "undone": 0}
        for a in actions:
            evidence = self._plans.evidence_for_action(a.id)
            for e in evidence:
                _remember_related(e.source_item_id, e.excerpt)
            if a.suppressed_by and suppressed_notice is None:
                sd = self._standing.get(user_id, a.suppressed_by)
                if sd:
                    suppressed_notice = f'1 action was suppressed by your rule "{sd.statement}"'
            if a.status in execution_counts:
                execution_counts[a.status] += 1
            if a.status == "done":
                by_kind_done[a.kind] = by_kind_done.get(a.kind, 0) + 1

            action_views.append({
                "id": a.id, "seq": a.seq, "kind": a.kind, "title": a.title, "rationale": a.rationale,
                "payload": a.payload, "reversibility": a.reversibility, "blast_radius": a.blast_radius,
                "confidence": a.confidence, "confidence_inputs": a.confidence_inputs,
                "evidence": [{"source_item_id": e.source_item_id, "excerpt": e.excerpt} for e in evidence],
                "status": a.status, "suppressed_by": a.suppressed_by,
                "expected_outcome": _expected_outcome(a.kind, a.payload),
                "risk_level": _risk_level(a.reversibility, a.confidence, self._settings.praxis_confidence_floor),
                "suggested_draft": _suggested_draft(a.payload),
            })

        brief = None
        if claims:
            sections = run.brief_sections or {}
            reading_seconds = max(15, round(sum(len(c.text.split()) for c in claims) / 3))
            brief = {
                "executive_summary": sections.get("executive_summary", ""),
                "key_insights": sections.get("key_insights", []),
                "suggested_priorities": sections.get("suggested_priorities", []),
                "recommendations": sections.get("recommendations", []),
                "open_questions": sections.get("open_questions", []),
                "claims": claim_views,
                "assumptions": (run.structured_goal or {}).get("ambiguities", []),
                "risks": sections.get("risks", []),
                "reading_seconds": reading_seconds,
            }

        related_items = {
            kind: sorted(items.values(), key=lambda v: v["title"])
            for kind, items in related_by_kind.items()
        }

        execution_summary = None
        decided = sum(1 for a in actions if a.status in _DECIDED_STATUSES)
        if decided > 0 and run.status in ("done", "closed"):
            standing_decision_created = any(
                sd.source_run_id == run_id for sd in self._standing.list_active(user_id)
            )
            execution_summary = {
                **execution_counts,
                "by_kind": by_kind_done,
                # "Memory" here means the Standing Decisions/learned-facts
                # store; a rule created or offered from this run is what
                # actually touches it — execution success alone doesn't.
                "memory_updated": standing_decision_created or bool(run.learn_offer),
                "standing_decision_created": standing_decision_created,
                "ledger_recorded": decided,
            }

        return {
            "run_id": run.id, "goal_text": run.goal_text, "stage": run.stage, "status": run.status,
            "structured_goal": run.structured_goal, "brief": brief, "related_items": related_items,
            "actions": action_views, "suppressed_notice": suppressed_notice, "learn_offer": run.learn_offer,
            "execution_summary": execution_summary,
            "failure_code": run.failure_code, "failure_message": run.failure_message,
            "created_at": run.created_at, "completed_at": run.completed_at,
        }
