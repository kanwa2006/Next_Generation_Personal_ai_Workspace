"""LLMProvider port (ADR-003). Business logic depends only on this — never on a
concrete SDK. providers/gemini.py is the only file permitted to import google.genai.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

ModelTier = Literal["fast", "balanced"]


@dataclass
class Completion:
    text: str
    model: str
    key_index: int
    input_tokens: int
    output_tokens: int
    retries: int = 0


class LLMProvider(Protocol):
    async def complete(
        self,
        *,
        system: str,
        messages: list[dict[str, str]],
        schema: dict,
        tier: ModelTier,
    ) -> Completion:
        """Return structured JSON output (as text) conforming to `schema`."""
        ...

    async def probe(self) -> dict[str, list[str]]:
        """Return which configured models are actually reachable, per tier."""
        ...
