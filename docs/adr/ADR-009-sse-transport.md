# ADR-009 — SSE over fetch + ReadableStream, not EventSource or WebSocket

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Interface Engineer + System Architect (Gate S)

## Context
The orchestration UX depends on live progress: narrated stages, evidence appearing as it is found, per-action
execution status. Communication is one-directional (server → client); every client-initiated action is an ordinary
REST call.

## Decision
**Server-Sent Events over `fetch()` + `ReadableStream`**, with the SSE frame parser written by hand
(`lib/sse.ts`, ~40 lines).

- Endpoint: `GET /api/v1/runs/{id}/stream`, `text/event-stream`, FastAPI `StreamingResponse`.
- Auth: standard `Authorization: Bearer` header.
- Reconnect: `?from_seq=N` replays missed events from `run_events`.
- Heartbeat every 15 s so intermediaries do not close the connection.
- **The stream is an accelerator, never the source of truth.** Full state is always reconstructible from
  `GET /runs/{id}`, and the client falls back to polling if the stream drops.

## Alternatives considered

| Option | Why rejected |
|---|---|
| **`EventSource`** | Cannot send custom headers. The universal workaround is `?token=...`, which leaks a credential into server logs, browser history, and `Referer` headers. **Rejected on security grounds** — this is the decision this ADR exists to record. |
| `EventSource` + short-lived signed stream token | Removes the leak's severity but not the leak, and adds a second token type, an issuing endpoint, and an expiry policy. More surface for less benefit. |
| **WebSocket** | Bidirectional infrastructure for a one-directional problem. Adds connection lifecycle management, a separate auth handshake, proxy/CORS complications, and no reconnect-with-replay for free. |
| **Polling** | 500 ms polling would produce a jerky narration and ~12 wasted requests per run. Acceptable as a *fallback*, not as the primary path. |
| A streaming library (socket.io etc.) | A dependency and a protocol to avoid writing 40 lines of frame parsing. |

## Trade-offs
- **Gain:** no token in any URL, anywhere in the system. Consistent with the auth model (ADR-004).
- **Gain:** no WebSocket infrastructure, no upgrade handshake, no separate auth path.
- **Gain:** replay-from-sequence is trivial because `run_events` is already append-only with a `seq` — the audit
  trail and the stream are the same record.
- **Cost:** ~40 lines of hand-written SSE parsing, because we cannot use the browser's built-in `EventSource`.
  Small, well-understood, and unit-testable.
- **Cost:** no automatic browser reconnection (an `EventSource` feature). We implement reconnect explicitly, which
  we wanted anyway in order to pass `from_seq`.

## Consequences
- `lib/sse.ts` parses frames and must handle chunk boundaries splitting an event mid-frame — this is the one
  genuinely fiddly part and it gets a unit test.
- `run_events` serves double duty: the live stream and the permanent audit record. One source of truth for both.
- Event types are frozen in `docs/06 §4`: `stage.started` · `stage.progress` · `stage.completed` ·
  `evidence.found` · `plan.ready` · `action.status` · `run.degraded` · `run.failed` · `run.completed` · `heartbeat`.
- The UI must never enter a state it can only leave via a stream event. Every stream event has a corresponding
  reconciliation path from `GET /runs/{id}`.

## Future
If a genuinely bidirectional feature appears (live collaborative approval, for example), revisit WebSocket. Nothing
in the MVP or the near roadmap needs it.
