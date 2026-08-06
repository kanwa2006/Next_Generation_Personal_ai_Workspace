"""GROUND ⚙ — the trust gate (ADR-012). Deterministic, no model call.

Resolves every citation, demotes unsupported claims to `unverified` rather
than hiding them, validates action kinds against the connector, computes
reversibility/blast-radius/confidence, and applies Standing Decisions."""
from __future__ import annotations

import time

from app.core.config import Settings
from app.ports.connector import WorkspaceConnector
from app.repositories.plan_repository import PlanRepository
from app.runtime.confidence import compute_confidence
from app.runtime.io_models import DraftAction
from app.runtime.state import RunState, Stage, StageDiagnostic

_PRESERVES_BY_KIND = {
    "send_email": ["your calendar", "other recipients"],
    "create_event": ["existing events", "email"],
    "update_event": ["other attendees' other events"],
    "share_document": ["document content", "other shares"],
    "create_note": ["existing notes"],
    "create_task": ["existing tasks"],
    "delete_thread": [],
}


def _blast_radius(action: DraftAction) -> dict:
    touches: list[str] = []
    payload = action.payload
    for to in payload.get("to", []) or []:
        touches.append(f"recipient:{to}")
    if payload.get("attach_document_id"):
        touches.append(f"document:{payload['attach_document_id']}")
    if payload.get("subject"):
        touches.append(f"thread:{payload['subject']}")
    if payload.get("title") and not touches:
        touches.append(f"event:{payload['title']}")
    if not touches:
        touches = [action.kind]
    return {"touches": touches, "preserves": _PRESERVES_BY_KIND.get(action.kind, [])}


def _condition_matches(condition: dict, payload: dict) -> bool:
    field = condition.get("field") if condition else None
    if field is None:
        return True
    actual = payload.get(field)
    if actual is None:
        return False
    op = condition.get("operator")
    value = condition.get("value")
    if op == "gte":
        return actual >= value
    if op == "gt":
        return actual > value
    if op == "lte":
        return actual <= value
    if op == "eq":
        return actual == value
    return False


class GroundStage:
    def __init__(self, plan_repo: PlanRepository, connector: WorkspaceConnector, settings: Settings) -> None:
        self._repo = plan_repo
        self._connector = connector
        self._settings = settings

    async def run(self, state: RunState) -> RunState:
        t0 = time.monotonic()
        draft = state.draft_plan
        context = state.context
        assert draft is not None and context is not None

        valid_source_ids = {i.source_item_id for i in context.items}
        item_by_id = {i.source_item_id: i for i in context.items}
        capabilities = self._connector.capabilities()

        any_verified = False
        for seq, claim in enumerate(draft.claims, start=1):
            valid_citations = [sid for sid in claim.source_item_ids if sid in valid_source_ids]
            status = "verified" if valid_citations else "unverified"
            any_verified = any_verified or bool(valid_citations)
            row = self._repo.add_claim(run_id=state.run_id, seq=seq, text=claim.text, status=status)
            for sid in valid_citations:
                self._repo.add_claim_citation(row.id, sid, item_by_id[sid].excerpt)

        if draft.claims and not any_verified:
            state.stage = Stage.FAILED
            state.status = "failed"  # type: ignore[assignment]
            state.failure_code = "GROUNDING_FAILED"
            state.failure_message = "I couldn't build a plan I can stand behind — no claim could be verified against your workspace."
            self._repo.commit()
            state.diagnostics.append(StageDiagnostic(stage="ground", duration_ms=(time.monotonic() - t0) * 1000))
            return state

        for seq, action in enumerate(draft.actions, start=1):
            cap = capabilities.get(action.kind)
            if cap is None or not cap.supported:
                continue  # dropped silently — an unsupported kind should never have reached here

            valid_evidence = [sid for sid in action.source_item_ids if sid in valid_source_ids]
            citation_validity_rate = (
                len(valid_evidence) / len(action.source_item_ids) if action.source_item_ids else 0.0
            )
            newest_iso = max((item_by_id[sid].occurred_at for sid in valid_evidence), default=None)

            suppressed_by = None
            for sd in context.standing_decisions:
                if sd["applies_to_kind"] in (action.kind, "*") and _condition_matches(sd["condition"], action.payload):
                    suppressed_by = sd["id"]
                    break

            confidence, confidence_inputs = compute_confidence(
                distinct_valid_sources=len(set(valid_evidence)),
                newest_source_iso=newest_iso,
                citation_validity_rate=citation_validity_rate,
                standing_conflict=suppressed_by is not None,
                settings=self._settings,
            )

            row = self._repo.add_action(
                run_id=state.run_id, seq=seq, kind=action.kind, title=action.title,
                rationale=action.rationale, payload=action.payload,
                reversibility=cap.reversibility, blast_radius=_blast_radius(action),
                confidence=confidence, confidence_inputs=confidence_inputs,
                suppressed_by=suppressed_by, status="proposed",
            )
            for sid in valid_evidence:
                self._repo.add_action_evidence(row.id, sid, item_by_id[sid].excerpt)

        self._repo.commit()
        state.stage = Stage.AWAIT_APPROVAL
        state.diagnostics.append(StageDiagnostic(stage="ground", duration_ms=(time.monotonic() - t0) * 1000))
        return state
