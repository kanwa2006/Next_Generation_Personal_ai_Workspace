# API Contracts

**Status:** Frozen before frontend implementation begins. The frontend generates its types from this schema and
never guesses backend behaviour.

Base path: `/api/v1` · Auth: `Authorization: Bearer <access_token>` unless noted · Content type: `application/json`

---

## 1. Conventions

**Success** returns the resource directly — no `{data: ...}` wrapper. The HTTP status carries the outcome.

**Error** always returns this shape, and only this shape:

```json
{
  "error": {
    "code": "PROVIDER_UNAVAILABLE",
    "message": "Praxis can't reach its reasoning service right now.",
    "detail": { "field": "email" },
    "request_id": "01J8XQ2K3M4N5P6Q7R8S9T0V"
  }
}
```

| Rule | |
|---|---|
| `code` | Stable `SCREAMING_SNAKE` string. The frontend branches on this, never on `message`. |
| `message` | Written for a human. Never contains a stack trace, exception class, SQL, or provider detail. |
| `detail` | Optional, structured. Field errors only. |
| `request_id` | Always present. Rendered in small type on error screens so a user can quote it. |

**Pagination:** `?limit=` (default 20, max 100) and `?cursor=`. Responses return `{items: [...], next_cursor: string|null}`.

**Idempotency:** `POST /runs` and `POST /runs/{id}/execute` accept `Idempotency-Key`. Replaying returns the original
result rather than creating a duplicate.

---

## 2. Authentication

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/auth/register` | — | Create account |
| POST | `/auth/login` | — | Issue tokens |
| POST | `/auth/refresh` | cookie | Rotate tokens |
| POST | `/auth/logout` | cookie | Revoke the token family |
| GET | `/auth/me` | Bearer | Current user |

### `POST /auth/register`
```jsonc
// request
{ "email": "priya@example.com", "password": "…", "display_name": "Priya" }
// 201
{ "user": { "id": "…", "email": "…", "display_name": "Priya" },
  "access_token": "eyJ…", "expires_in": 600 }
// + Set-Cookie: praxis_refresh=…; HttpOnly; Secure; SameSite=Lax; Path=/api/v1/auth; Max-Age=604800
```
Password policy: ≥ 10 characters. Errors: `422 VALIDATION_ERROR`, `409 EMAIL_TAKEN`.
Rate limit: 5 / 15 min / IP.

### `POST /auth/login`
Same response shape. Errors: `401 INVALID_CREDENTIALS` (identical message and timing for unknown email and wrong
password — no user enumeration). Rate limit: 10 / 15 min / IP.

### `POST /auth/refresh`
No body; reads the cookie. Returns a new access token and sets a **new** refresh cookie. Reusing an already-rotated
token returns `401 TOKEN_REUSE_DETECTED` and revokes the entire family.

### `GET /auth/me`
`200 { "id", "email", "display_name", "workspace": { "connector": "simulated", "label": "Demo Workspace" } }`

> `workspace.label` is what the header badge renders. The client never hardcodes it — the honesty rule is enforced
> by the API, not by frontend discipline.

---

## 3. Workspace

### `GET /workspace/summary`
Powers the home screen. **No model call. Target < 80 ms.**
```jsonc
{
  "greeting_name": "Priya",
  "attention": [
    { "id": "…", "severity": "high",
      "statement": "A commitment to Northwind is 9 days old and unfulfilled",
      "entity_ids": ["…"], "suggested_goal": "Prepare tomorrow's Northwind review" }
  ],
  "in_flight": [ { "run_id": "…", "goal_text": "…", "stage": "await_approval" } ],
  "recent": [ { "run_id": "…", "goal_text": "…", "completed_at": "…",
                "approved": 4, "rejected": 1 } ],
  "source_counts": { "email": 18, "event": 9, "document": 7, "note": 6 }
}
```
`attention` comes from deterministic rules over the entity graph. `suggested_goal` pre-fills the goal bar — it never
starts a run.

### `GET /workspace/items/{id}`
The evidence drawer. Returns the full source item plus linked entities.
Errors: `404 NOT_FOUND` (also returned when the item belongs to another user — never `403`, which would confirm
existence).

---

## 4. Runs

| Method | Path | Purpose |
|---|---|---|
| POST | `/runs` | Create a run and start the pipeline |
| GET | `/runs` | List (paginated) |
| GET | `/runs/{id}` | Full run state — the polling fallback |
| GET | `/runs/{id}/stream` | SSE |
| POST | `/runs/{id}/cancel` | Cancel before execution |
| POST | `/runs/{id}/decisions` | Record decisions (batch) |
| POST | `/runs/{id}/execute` | Execute approved actions |
| POST | `/runs/{id}/actions/{action_id}/undo` | Undo a reversible action |

### `POST /runs`
```jsonc
// request
{ "goal_text": "Get me ready for tomorrow's Northwind review" }
// 202 — returns immediately, before any model call
{ "run_id": "…", "status": "running", "stage": "interpret", "created_at": "…" }
```
Constraints: `goal_text` 3–500 chars. Rate limit: 20 / hour / user.
The client navigates to `/run/{id}` and opens the stream. **Target: < 300 ms.**

### `GET /runs/{id}`
The complete state — the source of truth. Used on load, on reconnect, and whenever the stream drops.

```jsonc
{
  "run_id": "…", "goal_text": "…", "stage": "await_approval", "status": "awaiting_approval",
  "structured_goal": { "intent": "meeting_preparation", "time_window": {"from":"…","to":"…"},
                       "deliverables": ["agenda","commitment_closure"], "ambiguities": [] },
  "brief": {
    "claims": [
      { "id":"c1", "seq":1, "text":"Tomorrow's Northwind review is 9:30–10:15 with Ravi Menon and two others.",
        "status":"verified",
        "citations":[{"source_item_id":"si_…","kind":"event","title":"Northwind Q3 Review","excerpt":"09:30–10:15"}] },
      { "id":"c5", "seq":5, "text":"Ravi may have already seen an earlier version.",
        "status":"unverified", "citations":[] }
    ],
    "assumptions": ["\"Tomorrow\" resolved to Thu 6 Aug in Asia/Kolkata"],
    "risks": ["The pricing sheet has not been reviewed by Finance"],
    "reading_seconds": 41
  },
  "actions": [
    { "id":"a1", "seq":1, "kind":"send_email",
      "title":"Send the revised pricing sheet to Ravi Menon",
      "rationale":"You committed to this on 27 Jul; it was never sent.",
      "payload": { "to":["ravi@northwind.example"], "subject":"Revised Q3 pricing",
                   "body":"Hi Ravi, …", "attach_document_id":"si_…" },
      "reversibility":"time_boxed",
      "blast_radius": { "touches":["thread:Q3 commercials","document:Pricing v3"],
                        "preserves":["calendar","other recipients"] },
      "confidence": 0.86,
      "confidence_inputs": { "distinct_valid_sources":3, "recency":0.79,
                             "citation_validity_rate":1.0, "standing_conflict":false },
      "evidence": [ {"source_item_id":"si_…","excerpt":"I'll get you revised pricing by end of week"} ],
      "status":"proposed", "suppressed_by": null }
  ],
  "suppressed_notice": "1 action was suppressed by your rule \"Never propose calendar changes after 18:00\".",
  "executions": [],
  "diagnostics": { "stages":[{"stage":"plan","duration_ms":2410,"model":"gemini-2.5-flash","retries":0}] }
}
```

`diagnostics` is returned only when `PRAXIS_DEBUG=true`. It never reaches a deployed client.

### `GET /runs/{id}/stream` — SSE
`text/event-stream`, `Authorization` header (consumed via `fetch` + `ReadableStream`; see ADR-009).
Optional `?from_seq=` replays missed events after a reconnect.

```
event: stage.started
data: {"seq":1,"stage":"retrieve","label":"Gathering context from 4 sources"}

event: evidence.found
data: {"seq":2,"item_id":"si_…","kind":"email","title":"Re: Q3 commercials"}

event: stage.completed
data: {"seq":3,"stage":"retrieve","duration_ms":118,"summary":{"email":6,"event":3,"document":3,"note":2}}

event: plan.ready
data: {"seq":9,"run_id":"…"}

event: heartbeat
data: {}
```

Event types: `stage.started` · `stage.progress` · `stage.completed` · `evidence.found` · `plan.ready` ·
`action.status` · `run.degraded` · `run.failed` · `run.completed` · `heartbeat` (15 s).

**The stream is an accelerator, never the source of truth.** Any client may reconstruct full state from
`GET /runs/{id}`.

### `POST /runs/{id}/decisions`
```jsonc
// request — batch; all-or-nothing
{ "decisions": [
    { "action_id":"a1", "verdict":"approve" },
    { "action_id":"a2", "verdict":"modify",
      "final_payload": { "…": "edited" } },
    { "action_id":"a3", "verdict":"reject", "reason_chip":"too_late_in_day" },
    { "action_id":"a4", "verdict":"defer" }
] }
// 200
{ "recorded": 4, "approved": 2, "run_status": "awaiting_approval" }
```
Rules enforced server-side, not in the UI:
- `modify` requires `final_payload`; the original is preserved in the ledger.
- An action already `executing` or `done` returns `409 DECISION_TOO_LATE`.
- The server writes `evidence_snapshot` at this moment. This is what makes the Ledger an audit trail.
- Errors: `422 VALIDATION_ERROR`, `404 NOT_FOUND`, `409 DECISION_TOO_LATE`.

### `POST /runs/{id}/execute`
```jsonc
{ "action_ids": ["a1","a2"] }        // omit to execute everything approved
// 202 { "run_id":"…", "status":"executing", "queued": 2 }
```
Guard: every id must have a stored `approve` decision. Otherwise `409 NOT_APPROVED` — and the server logs an
`ApprovalViolationError` tripwire, because reaching this state means a bug in the core promise of the product.
Progress arrives via `action.status` events.

### `POST /runs/{id}/actions/{action_id}/undo`
`200 { "action_id":"…", "status":"undone", "undone_at":"…" }`
Errors: `409 UNDO_EXPIRED`, `409 NOT_REVERSIBLE`, `404 NOT_FOUND`.

### `POST /runs/{id}/cancel`
Valid while `running` or `awaiting_approval`. Never valid during `executing` — a half-cancelled execution is worse
than a completed one. `200 { "status": "closed" }` · `409 CANNOT_CANCEL`.

---

## 5. Memory

| Method | Path | Purpose |
|---|---|---|
| GET | `/memory` | Everything Praxis has learned |
| DELETE | `/memory/{id}` | Permanent, immediate |
| GET | `/memory/standing-decisions` | Active rules |
| POST | `/memory/standing-decisions` | Accept a pending offer |
| DELETE | `/memory/standing-decisions/{id}` | Revoke |

```jsonc
// GET /memory → 200
{ "standing_decisions": [
    { "id":"sd_1", "statement":"Never propose calendar changes after 18:00.",
      "applies_to_kind":"update_event", "effect":"suppress",
      "source_run_id":"r_…", "evidence_count":2, "created_at":"…" } ],
  "learned": [
    { "id":"m_1", "kind":"contact",
      "statement":"Ravi Menon prefers short emails with the ask in the first line.",
      "source_run_id":"r_…", "confidence":0.7, "created_at":"…" } ] }
```

```jsonc
// POST /memory/standing-decisions
{ "offer_id": "off_…", "accept": true }   // 201 → the created rule, or 204 when declined
```
`DELETE` on either resource is **hard and immediate** — no confirmation step in the API, no soft-delete visible to
the user. Memory the user cannot delete is surveillance.

---

## 6. Ledger

### `GET /ledger?limit=&cursor=&verdict=&from=&to=`
```jsonc
{ "items": [
    { "decision_id":"d_1", "run_id":"r_…", "goal_text":"Get me ready for tomorrow's Northwind review",
      "action_title":"Send the revised pricing sheet to Ravi Menon",
      "verdict":"approve", "decided_at":"…",
      "execution": { "status":"done", "verification":"verified",
                     "undo_available_until":"…" },
      "evidence_snapshot": [ { "kind":"email", "title":"Re: Q3 commercials",
                               "excerpt":"I'll get you revised pricing by end of week" } ] } ],
  "next_cursor": null }
```
Read-only. There is no write, update, or delete endpoint for the ledger — by design.

---

## 7. System

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/system/health` | — | `{"status":"ok","version":"…","database":"ok","provider":"ok"\|"degraded"}` |
| GET | `/system/providers` | Bearer + `PRAXIS_DEBUG` | Key-pool health |

```jsonc
// GET /system/providers — development only, 404 otherwise
{ "provider":"gemini",
  "models": { "fast":["gemini-2.5-flash-lite"], "balanced":["gemini-2.5-flash"] },
  "unreachable_models": ["gemini-3.5-flash"],
  "keys": [ { "index":1, "state":"healthy", "requests":42, "failures":0 },
            { "index":2, "state":"cooling", "cooldown_remaining_s":37, "last_error":"quota" } ] }
```
Key values are **never** returned — only index and health. This endpoint returns `404` unless `PRAXIS_DEBUG=true`,
so it cannot be probed in a deployed configuration.

---

## 8. Status code usage

| Code | When |
|---|---|
| 200 | Success with a body |
| 201 | Resource created |
| 202 | Accepted, work continues asynchronously (`POST /runs`, `/execute`) |
| 204 | Success, no body (delete, declined offer) |
| 401 | Missing/expired/invalid access token → client refreshes once, then signs out |
| 403 | Authenticated but not permitted (rare; cross-user access returns 404 instead) |
| 404 | Not found **or** not yours |
| 409 | State conflict (`DECISION_TOO_LATE`, `NOT_APPROVED`, `UNDO_EXPIRED`) |
| 422 | Validation failure with field detail |
| 429 | Rate limited; `Retry-After` present |
| 502 | Upstream provider or connector failed unrecoverably |
| 503 | Temporarily unavailable; retry is safe |

---

## 9. Frontend contract obligations

1. Types are **generated** from the OpenAPI schema into `frontend/src/types/api.ts`. Hand-written API types are a
   review finding.
2. Branch on `error.code`, never on `error.message`.
3. On `401`, attempt exactly one refresh, then sign out. Never loop.
4. Treat the SSE stream as an accelerator; `GET /runs/{id}` is authoritative.
5. Never render model-authored text as HTML. Plain text only.
6. Never construct a decision or execution request the server has not authorised — the server re-validates
   regardless, and a mismatch is a bug worth failing loudly on.
