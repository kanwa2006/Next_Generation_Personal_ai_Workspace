# ADR-013 — Centralised error taxonomy with a single response envelope

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Platform Engineer

## Context
Failures in this system come from many places — validation, auth, the provider, connectors, execution, state
conflicts. A product whose thesis is trust cannot show a stack trace or an exception class to a user.

## Decision

**One base exception**, `AppError(code, message, http_status, detail=None)`, with a closed set of subclasses.
**One response envelope**, always:

```json
{"error": {"code":"DECISION_TOO_LATE","message":"…","detail":{},"request_id":"01J8…"}}
```

| Class | HTTP | Retryable | User-facing behaviour |
|---|---|---|---|
| `ValidationError` | 422 | no | Which field, and what is wrong |
| `AuthError` | 401 | no | Sign in again |
| `ForbiddenError` | 403 | no | Rare — cross-user access returns 404 instead |
| `NotFoundError` | 404 | no | "That's no longer here" |
| `ConflictError` | 409 | no | "This changed while you were deciding" |
| `RateLimitError` | 429 | yes | "Too many requests" + `Retry-After` |
| `ProviderTransientError` | 503 | auto | **Nothing** — retried on the next key |
| `ProviderQuotaError` | 503 | auto | **Nothing** — key rotated internally |
| `ProviderFatalError` | 502 | no | "Praxis can't reach its reasoning service. Your work is safe." |
| `ConnectorError` | 502 | sometimes | "Couldn't reach {source}. Here's what did work." |
| `ApprovalViolationError` | 409 | no | "That action wasn't approved" — **tripwire, logged at error level** |
| `ExecutionError` | per-action | sometimes | Per-card failure with a Retry |
| `ConfigurationError` | — | no | **Fails at startup, never at request time** |

Three rules govern every user-facing message:
1. State **what happened**, **what still worked**, and **what to do next** — in that order.
2. Never a stack trace, HTTP status, exception class, SQL, or provider detail.
3. Always carry `request_id`, rendered in small type, and nothing else technical.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Raise `HTTPException` at call sites | Couples services to FastAPI, violating the boundary rule (ADR-001), and scatters user-facing copy across the codebase. |
| Return error tuples / result objects | Verbose in Python and easy to ignore. Exceptions with a global handler are idiomatic and cannot be silently dropped. |
| Let FastAPI's default handler format errors | Leaks internal structure and produces inconsistent shapes the frontend cannot branch on. |
| Frontend branches on `message` | Copy changes break behaviour. Branch on `code`. |
| Generic "Something went wrong" for everything | Fastest to build, and destroys trust — the user cannot tell whether their data is safe. |
| Surface provider errors to the user | The user should never learn that key #3 hit quota. That is our problem, handled internally. |

## Trade-offs
- **Gain:** one place defines every user-facing failure message, so the tone stays consistent under time pressure.
- **Gain:** the frontend branches on stable codes; error copy can change freely.
- **Gain:** `ConfigurationError` at startup converts a class of runtime surprises into a boot failure, which is
  always cheaper.
- **Cost:** a taxonomy to maintain. Small — it is a closed set, defined once.

## Consequences
- `PRAXIS_DEBUG=false` guarantees no traceback leaves the process.
- A log redaction filter strips key-like patterns before any log line is written.
- **`ApprovalViolationError` is a tripwire, not an ordinary error.** Reaching it means the central promise of the
  product has a bug; it is logged at error level with full run context.
- Provider transient and quota errors are handled inside the provider layer and never reach a route. If one does,
  that itself is a bug.
- The frontend's error copy comes from `docs/02 §6` and is written before the error path is implemented, not after.

## Future
If deployed for real, `request_id` becomes the correlation key for log search. The structure already supports it —
nothing needs to change.
