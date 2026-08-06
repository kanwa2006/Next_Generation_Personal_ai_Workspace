"""FakeLLMProvider — lets the whole runtime engine run offline against
recorded fixtures (docs/03 §14, ADR-002)."""
from __future__ import annotations

from app.ports.llm import Completion, ModelTier


class FakeLLMProvider:
    def __init__(self, responses: dict[str, str] | None = None) -> None:
        # Keyed by an arbitrary "stage" hint the caller passes via the last
        # message's content prefix, or falls back to `default`.
        self._responses = responses or {}
        self.calls: list[dict] = []

    async def complete(self, *, system: str, messages: list[dict[str, str]], schema: dict, tier: ModelTier) -> Completion:
        self.calls.append({"system": system, "messages": messages, "schema": schema, "tier": tier})
        key = next((k for k in self._responses if k in (messages[-1]["content"] if messages else "")), "default")
        text = self._responses.get(key, self._responses.get("default", "{}"))
        return Completion(text=text, model="fake-model", key_index=1, input_tokens=0, output_tokens=0)

    async def probe(self) -> dict[str, list[str]]:
        return {"fast": ["fake-model"], "balanced": ["fake-model"]}
