"""PLAN 🧠 — brief claims + proposed actions, all cited (docs/04).

On failure, degrades to a context-only brief rather than dying — partial
value beats a dead end, and the failure is presented honestly (docs/04 §7)."""
from __future__ import annotations

import json
import time

from app.ports.connector import WorkspaceConnector
from app.ports.llm import LLMProvider
from app.runtime.io_models import DraftAction, DraftClaim, DraftPlan
from app.runtime.prompts.plan_v1 import SYSTEM_PROMPT
from app.runtime.state import RunState, Stage, StageDiagnostic


def _context_only_fallback(state: RunState) -> DraftPlan:
    assert state.context is not None
    claims = [
        DraftClaim(text=f"Found: {item.title}", source_item_ids=[item.source_item_id])
        for item in state.context.items[:5]
    ]
    return DraftPlan(
        claims=claims, actions=[],
        assumptions=["The planner was unavailable, so no actions could be proposed — only the gathered context."],
        risks=[],
    )


class PlanStage:
    def __init__(self, provider: LLMProvider, connector: WorkspaceConnector) -> None:
        self._provider = provider
        self._connector = connector

    async def run(self, state: RunState) -> RunState:
        t0 = time.monotonic()
        goal = state.structured_goal
        context = state.context
        assert goal is not None and context is not None

        capabilities = self._connector.capabilities()
        user_message = json.dumps({
            "goal": goal.model_dump(),
            "context_items": [
                {"id": i.source_item_id, "kind": i.kind, "title": i.title, "excerpt": i.excerpt}
                for i in context.items
            ],
            "supported_action_kinds": list(capabilities.actions.keys()),
            "standing_decisions": context.standing_decisions,
        })

        try:
            completion = await self._provider.complete(
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
                schema=DraftPlan.model_json_schema(),
                tier="balanced",
            )
            data = json.loads(completion.text)
            draft = DraftPlan.model_validate(data)
            # Defence-in-depth: strip any action kind the model invented anyway.
            draft.actions = [a for a in draft.actions if a.kind in capabilities.actions]
            state.draft_plan = draft
            state.diagnostics.append(StageDiagnostic(
                stage="plan", duration_ms=(time.monotonic() - t0) * 1000,
                model=completion.model, key_index=completion.key_index, retries=completion.retries,
            ))
        except Exception as exc:  # noqa: BLE001
            state.draft_plan = _context_only_fallback(state)
            state.stage = Stage.DEGRADED
            state.diagnostics.append(StageDiagnostic(
                stage="plan", duration_ms=(time.monotonic() - t0) * 1000,
                detail={"fallback": True, "error": str(exc)},
            ))
        return state
