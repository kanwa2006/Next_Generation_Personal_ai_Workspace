"""INTERPRET 🧠 — goal text to structured goal. Nothing else (docs/04)."""
from __future__ import annotations

import json
import re
import time

from app.ports.llm import LLMProvider
from app.runtime.io_models import StructuredGoal
from app.runtime.prompts.interpret_v1 import SYSTEM_PROMPT
from app.runtime.state import RunState, StageDiagnostic

_STOPWORDS = {
    "the", "a", "an", "for", "to", "of", "and", "my", "me", "get", "on",
    "in", "with", "please", "help", "this", "that", "is", "are",
}


def _keyword_fallback(goal_text: str) -> StructuredGoal:
    """Never dies here — a run must not fail just because INTERPRET's model
    call failed twice (docs/04 §7)."""
    words = [w.strip(".,!?'\"").lower() for w in goal_text.split()]
    candidates = [w for w in words if len(w) > 3 and w not in _STOPWORDS]
    subjects = [w.capitalize() for w in candidates[:5]]
    return StructuredGoal(
        intent=goal_text[:80],
        subject_entities=subjects,
        deliverables=[],
        ambiguities=["Interpretation fell back to keyword extraction — the reasoning service was unavailable."],
    )


class InterpretStage:
    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider

    async def run(self, state: RunState) -> RunState:
        t0 = time.monotonic()
        try:
            completion = await self._provider.complete(
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": f"Goal: {state.goal_text}"}],
                schema=StructuredGoal.model_json_schema(),
                tier="fast",
            )
            data = json.loads(completion.text)
            state.structured_goal = StructuredGoal.model_validate(data)
            state.diagnostics.append(StageDiagnostic(
                stage="interpret", duration_ms=(time.monotonic() - t0) * 1000,
                model=completion.model, key_index=completion.key_index, retries=completion.retries,
            ))
        except Exception as exc:  # noqa: BLE001 — degrade, never crash the run here
            state.structured_goal = _keyword_fallback(state.goal_text)
            state.diagnostics.append(StageDiagnostic(
                stage="interpret", duration_ms=(time.monotonic() - t0) * 1000,
                detail={"fallback": True, "error": str(exc)},
            ))
        return state
