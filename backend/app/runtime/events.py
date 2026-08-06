"""In-process SSE event bus. The stream is an accelerator, never the source of
truth (ADR-009) — durable persistence happens separately via RunRepository
.append_event; this bus only fans out live events to connected subscribers."""
from __future__ import annotations

import asyncio


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[asyncio.Queue]] = {}

    def subscribe(self, run_id: str) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(run_id, []).append(q)
        return q

    def unsubscribe(self, run_id: str, q: asyncio.Queue) -> None:
        subs = self._subscribers.get(run_id)
        if subs and q in subs:
            subs.remove(q)
            if not subs:
                self._subscribers.pop(run_id, None)

    async def publish(self, run_id: str, event_type: str, payload: dict) -> None:
        for q in list(self._subscribers.get(run_id, [])):
            await q.put({"type": event_type, "payload": payload})
