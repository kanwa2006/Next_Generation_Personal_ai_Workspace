"""The ONLY file in the repository permitted to import google.genai (ADR-003).

If Google changes the SDK surface again (already observed: client.interactions
.create vs client.models.generate_content across their own docs on the same
day), the blast radius is this file alone.
"""
from __future__ import annotations

import asyncio
import json

from google import genai
from google.genai import types as genai_types

from app.providers.keypool import KeySlot


def _sanitize_schema(node: object) -> object:
    """Gemini's Developer API accepts only a restricted subset of JSON
    Schema: `additionalProperties` is rejected outright ("only supported in
    Gemini Enterprise Agent Platform mode"). Pydantic's model_json_schema()
    emits it for any bare `dict` field, so the provider adapter — not the
    domain models in runtime/io_models.py — is responsible for stripping it
    before the schema reaches the API (ADR-003: vendor quirks stay isolated
    to this one file)."""
    if isinstance(node, dict):
        return {
            key: _sanitize_schema(value)
            for key, value in node.items()
            if key != "additionalProperties"
        }
    if isinstance(node, list):
        return [_sanitize_schema(item) for item in node]
    return node


class GeminiTransport:
    """Thin wrapper around the google-genai SDK for a single key."""

    def __init__(self, slot: KeySlot, *, timeout_seconds: float = 30.0) -> None:
        self._slot = slot
        # Without an explicit timeout, a stalled request hangs the client
        # indefinitely — found live during validation: a 503 that should have
        # triggered our own retry/rotation logic instead just sat with no
        # response, no error, and no log line until something eventually gave
        # up far later than our own retry policy intends. HttpOptions.timeout
        # is milliseconds (google-genai convention).
        self._client = genai.Client(
            api_key=slot.value,
            http_options=genai_types.HttpOptions(timeout=int(timeout_seconds * 1000)),
        )

    async def generate(self, *, model: str, system: str, messages: list[dict[str, str]], schema: dict) -> str:
        contents = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in messages)
        sanitized_schema = _sanitize_schema(schema)

        def _call() -> str:
            response = self._client.models.generate_content(
                model=model,
                contents=contents,
                config=genai_types.GenerateContentConfig(
                    system_instruction=system,
                    response_mime_type="application/json",
                    response_schema=sanitized_schema,
                ),
            )
            text = getattr(response, "text", None)
            if text is None:
                raise ValueError("Gemini returned no text content")
            return text

        # google-genai's default client is synchronous. Calling it inline
        # inside this coroutine would block the entire single-threaded event
        # loop for the duration of every network round trip — freezing SSE
        # streams and every other in-flight request on the process, not just
        # the caller. asyncio.to_thread keeps this coroutine truly async.
        return await asyncio.to_thread(_call)

    async def list_reachable_models(self) -> set[str]:
        def _call() -> set[str]:
            reachable: set[str] = set()
            for m in self._client.models.list():
                actions = getattr(m, "supported_actions", None) or []
                if "generateContent" in actions:
                    name = getattr(m, "name", "") or ""
                    reachable.add(name.removeprefix("models/"))
            return reachable

        try:
            return await asyncio.to_thread(_call)
        except Exception:
            # A probe failure must never crash startup — the chain simply
            # isn't narrowed, and the first real call will surface the issue.
            return set()
