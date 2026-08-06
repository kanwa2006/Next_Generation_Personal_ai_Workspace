# PRAXIS API DOCUMENTATION

**Project Name:** Praxis  
**Document Type:** API Documentation  
**API Version:** v1.0  
**Protocol:** REST API / HTTP 1.1 / SSE (`text/event-stream`)  
**Content-Type:** `application/json`  
**Prepared By:** Team Praxis  
**Document Owner:** Bhavesh (Documentation Engineer)  

---

## 1. Overview
The Praxis REST API powers the Praxis personal AI workspace. It provides endpoints for user authentication, workspace summary retrieval, 8-stage goal execution pipeline orchestration, real-time event streaming via Server-Sent Events (SSE), batch action deck decision recording, server-validated action execution and undo, Standing Decisions memory management, append-only audit ledger queries, and system/provider key pool health diagnostics.

The API strictly enforces server-side authorization and approval checks. No external action (sending emails, modifying calendar events, updating documents) can be executed without a verified, recorded approval decision in the database.

---

## 2. Base URL
- **Production / Stage Base URL:** `/api/v1`
- **Local Development URL:** `http://localhost:8000/api/v1`

---

## 3. Authentication
Praxis uses a hybrid JWT and HTTP-only cookie authentication architecture:
- **Access Token:** Short-lived JWT (10 minutes, HS256) returned in request responses and stored strictly in browser memory. Sent via header:
  ```http
  Authorization: Bearer <access_token>
  ```
- **Refresh Token:** Opaque token stored in an `HttpOnly; Secure; SameSite=Lax` cookie scoped to `/api/v1/auth`. Refresh token rotation generates a new token on every refresh call (`POST /auth/refresh`). Detecting token reuse automatically revokes the entire token family.
- **Password Hashing:** Passwords are hashed using Argon2id (`argon2-cffi`).

---

## 4. Response & Error Envelopes

### Success Response Format
Success endpoints return the requested resource directly without unnecessary data wrappers:
```json
{
  "user": {
    "id": "usr_01J8XQ2K3M4N5P6Q7R8S9T0V",
    "email": "priya@example.com",
    "display_name": "Priya"
  },
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 600
}
```

### Standard Error Response Format
All error responses adhere to a single unified schema across the API:
```json
{
  "error": {
    "code": "PROVIDER_UNAVAILABLE",
    "message": "Praxis can't reach its reasoning service right now.",
    "detail": {
      "field": "email"
    },
    "request_id": "req_01J8XQ2K3M4N5P6Q7R8S9T0V"
  }
}
```

- **`code`:** Stable, machine-readable `SCREAMING_SNAKE_CASE` string. Frontend logic branches on `code`.
- **`message`:** Clear, human-readable description. Stack traces and raw internal exceptions are never exposed.
- **`detail`:** Optional key-value object containing validation field errors.
- **`request_id`:** Unique tracing identifier present on all error responses.

---

## 5. HTTP Status Codes

| Status Code | Description | Usage in Praxis API |
|---|---|---|
| **200 OK** | Success | Returned for standard GET, PUT, DELETE operations and decision submissions |
| **201 Created** | Created | Returned for account registration (`POST /auth/register`) and standing decision acceptance |
| **202 Accepted** | Accepted | Returned for async pipeline execution (`POST /runs`, `POST /runs/{id}/execute`) |
| **204 No Content** | No Content | Returned for successful resource deletions (`DELETE /memory/{id}`) |
| **401 Unauthorized** | Unauthorized | Missing, expired, or invalid JWT access token; token reuse detected |
| **403 Forbidden** | Forbidden | Operation not permitted for the authenticated user context |
| **404 Not Found** | Not Found | Resource does not exist or belongs to another user (prevents resource enumeration) |
| **409 Conflict** | Conflict | State violation (`DECISION_TOO_LATE`, `NOT_APPROVED`, `UNDO_EXPIRED`, `EMAIL_TAKEN`) |
| **422 Unprocessable Entity** | Validation Error | Request body fails Pydantic schema validation |
| **429 Too Many Requests** | Rate Limited | Rate limit exceeded; `Retry-After` header present |
| **502 Bad Gateway** | Upstream Error | Upstream LLM provider or external service failure |
| **503 Service Unavailable** | Unavailable | System temporarily overloaded or degraded |

---

## 6. Authentication APIs

### Register Account
- **Endpoint:** `POST /auth/register`
- **Auth Required:** No
- **Rate Limit:** 5 requests / 15 minutes / IP
- **Request Body:**
  ```json
  {
    "email": "priya@example.com",
    "password": "SecurePassword123!",
    "display_name": "Priya"
  }
  ```
- **Success Response (201 Created):**
  ```json
  {
    "user": {
      "id": "usr_01J8XQ2K3M4N5P6Q7R8S9T0V",
      "email": "priya@example.com",
      "display_name": "Priya"
    },
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "expires_in": 600
  }
  ```
  *Sets Cookie:* `praxis_refresh=<token>; HttpOnly; Secure; SameSite=Lax; Path=/api/v1/auth; Max-Age=604800`

### Login
- **Endpoint:** `POST /auth/login`
- **Auth Required:** No
- **Rate Limit:** 10 requests / 15 minutes / IP
- **Request Body:**
  ```json
  {
    "email": "priya@example.com",
    "password": "SecurePassword123!"
  }
  ```
- **Success Response (200 OK):** Identical to Register response.

### Refresh Token
- **Endpoint:** `POST /auth/refresh`
- **Auth Required:** Cookie (`praxis_refresh`)
- **Rate Limit:** 60 requests / hour / user
- **Success Response (200 OK):**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "expires_in": 600
  }
  ```
  *Sets New Cookie:* Rotated `praxis_refresh` cookie.

### Logout
- **Endpoint:** `POST /auth/logout`
- **Auth Required:** Cookie (`praxis_refresh`)
- **Success Response (200 OK):**
  ```json
  {
    "message": "Logged out successfully."
  }
  ```

### Get Current User Profile
- **Endpoint:** `GET /auth/me`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):**
  ```json
  {
    "id": "usr_01J8XQ2K3M4N5P6Q7R8S9T0V",
    "email": "priya@example.com",
    "display_name": "Priya",
    "workspace": {
      "connector": "simulated",
      "label": "Demo Workspace"
    }
  }
  ```

---

## 7. Workspace APIs

### Get Workspace Summary
- **Endpoint:** `GET /workspace/summary`
- **Auth Required:** Bearer Token
- **Target Response Time:** < 80 ms (No LLM call)
- **Success Response (200 OK):**
  ```json
  {
    "greeting_name": "Priya",
    "attention": [
      {
        "id": "att_01",
        "severity": "high",
        "statement": "A commitment to Northwind is 9 days old and unfulfilled",
        "entity_ids": ["item_email_northwind_01"],
        "suggested_goal": "Prepare tomorrow's Northwind review"
      }
    ],
    "in_flight": [],
    "recent": [],
    "source_counts": {
      "email": 18,
      "event": 9,
      "document": 7,
      "note": 6
    }
  }
  ```

### Get Workspace Item Detail
- **Endpoint:** `GET /workspace/items/{id}`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):** Full source item text, metadata, and connected entity relationship graph.

---

## 8. Goal Engine & Run Pipeline APIs

### Create Goal Run
- **Endpoint:** `POST /runs`
- **Auth Required:** Bearer Token
- **Rate Limit:** 20 requests / hour / user
- **Header:** `Idempotency-Key` (Optional)
- **Request Body:**
  ```json
  {
    "goal_text": "Get me ready for tomorrow's Northwind review"
  }
  ```
- **Success Response (202 Accepted):**
  ```json
  {
    "run_id": "run_01J8XQ2K3M4N5P6Q7R8S9T0V",
    "status": "running",
    "stage": "interpret",
    "created_at": "2026-08-06T11:30:00Z"
  }
  ```

### Get Authoritative Run State
- **Endpoint:** `GET /runs/{id}`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):** Returns complete authoritative `RunState` including structured goal, executive brief with citations, proposed action deck cards, execution state, and diagnostics.

### Stream Run Events (SSE)
- **Endpoint:** `GET /runs/{id}/stream`
- **Protocol:** `text/event-stream` over `fetch()` + `ReadableStream`
- **Header:** `Authorization: Bearer <access_token>`
- **Event Types:** `stage.started`, `stage.progress`, `stage.completed`, `evidence.found`, `plan.ready`, `action.status`, `run.degraded`, `run.failed`, `run.completed`, `heartbeat` (15s).

### Cancel Run
- **Endpoint:** `POST /runs/{id}/cancel`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):**
  ```json
  {
    "status": "closed"
  }
  ```

---

## 9. Approval & Decision APIs

### Submit Batch Action Decisions
- **Endpoint:** `POST /runs/{id}/decisions`
- **Auth Required:** Bearer Token
- **Request Body:**
  ```json
  {
    "decisions": [
      {
        "action_id": "act_01",
        "verdict": "approve"
      },
      {
        "action_id": "act_02",
        "verdict": "modify",
        "final_payload": {
          "to": ["ravi@northwind.example"],
          "subject": "Revised Q3 Pricing",
          "body": "Hi Ravi, attached is the revised pricing sheet as promised."
        }
      },
      {
        "action_id": "act_03",
        "verdict": "reject",
        "reason_chip": "too_late_in_day"
      }
    ]
  }
  ```
- **Success Response (200 OK):**
  ```json
  {
    "recorded": 3,
    "approved": 2,
    "run_status": "awaiting_approval"
  }
  ```

---

## 10. Execution & Undo APIs

### Execute Approved Actions
- **Endpoint:** `POST /runs/{id}/execute`
- **Auth Required:** Bearer Token
- **Header:** `Idempotency-Key` (Optional)
- **Request Body:**
  ```json
  {
    "action_ids": ["act_01", "act_02"]
  }
  ```
- **Success Response (202 Accepted):**
  ```json
  {
    "run_id": "run_01J8XQ2K3M4N5P6Q7R8S9T0V",
    "status": "executing",
    "queued": 2
  }
  ```

### Undo Reversible Action
- **Endpoint:** `POST /runs/{id}/actions/{action_id}/undo`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):**
  ```json
  {
    "action_id": "act_01",
    "status": "undone",
    "undone_at": "2026-08-06T11:35:00Z"
  }
  ```

---

## 11. Memory & Standing Decisions APIs

### Get All Memory & Standing Decisions
- **Endpoint:** `GET /memory`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):**
  ```json
  {
    "standing_decisions": [
      {
        "id": "sd_01",
        "statement": "Never propose calendar changes after 18:00.",
        "applies_to_kind": "update_event",
        "effect": "suppress",
        "created_at": "2026-08-06T10:00:00Z"
      }
    ],
    "learned": []
  }
  ```

### Delete Memory Entry
- **Endpoint:** `DELETE /memory/{id}`
- **Auth Required:** Bearer Token
- **Success Response (204 No Content):** Hard, immediate deletion.

### Accept Standing Decision Offer
- **Endpoint:** `POST /memory/standing-decisions`
- **Auth Required:** Bearer Token
- **Request Body:**
  ```json
  {
    "offer_id": "off_01",
    "accept": true
  }
  ```
- **Success Response (201 Created):** Returns created Standing Decision rule.

---

## 12. Audit Ledger APIs

### Query Audit Ledger
- **Endpoint:** `GET /ledger?limit=20&cursor=&verdict=approve`
- **Auth Required:** Bearer Token
- **Success Response (200 OK):**
  ```json
  {
    "items": [
      {
        "decision_id": "dec_01",
        "run_id": "run_01J8XQ2K3M4N5P6Q7R8S9T0V",
        "goal_text": "Get me ready for tomorrow's Northwind review",
        "action_title": "Send the revised pricing sheet to Ravi Menon",
        "verdict": "approve",
        "decided_at": "2026-08-06T11:32:00Z",
        "execution": {
          "status": "done",
          "verification": "verified",
          "undo_available_until": "2026-08-06T12:02:00Z"
        },
        "evidence_snapshot": [
          {
            "kind": "email",
            "title": "Re: Q3 commercials",
            "excerpt": "I'll get you revised pricing by end of week"
          }
        ]
      }
    ],
    "next_cursor": null
  }
  ```

---

## 13. System & Key Pool APIs

### Health Check
- **Endpoint:** `GET /system/health`
- **Auth Required:** No
- **Success Response (200 OK):**
  ```json
  {
    "status": "ok",
    "version": "0.1.0",
    "database": "ok",
    "provider": "ok"
  }
  ```

### Provider Key Pool Health (Debug Mode Only)
- **Endpoint:** `GET /system/providers`
- **Auth Required:** Bearer Token (`PRAXIS_DEBUG=true`)
- **Success Response (200 OK):**
  ```json
  {
    "provider": "gemini",
    "models": {
      "fast": ["gemini-2.5-flash-lite", "gemini-2.5-flash"],
      "balanced": ["gemini-2.5-flash", "gemini-2.5-flash-lite"]
    },
    "keys": [
      { "index": 1, "state": "healthy", "requests": 42, "failures": 0 },
      { "index": 2, "state": "cooling", "cooldown_remaining_s": 37, "last_error": "quota" }
    ]
  }
  ```

---

## 14. Validation Rules & Authorization Matrix

| Endpoint | Method | Role / Auth | Validation Rules |
|---|---|---|---|
| `/auth/register` | POST | Public | Email valid format; Password ≥ 10 chars |
| `/auth/login` | POST | Public | Email and Password required |
| `/auth/refresh` | POST | Cookie | Valid non-reused `praxis_refresh` cookie |
| `/workspace/summary` | GET | Bearer | User-isolated query (`user_id`) |
| `/runs` | POST | Bearer | `goal_text` 3–500 chars |
| `/runs/{id}/decisions` | POST | Bearer | Valid `action_id`, `verdict` in (`approve`, `modify`, `reject`, `defer`) |
| `/runs/{id}/execute` | POST | Bearer | All target `action_id`s must have stored `approve` decision |
| `/runs/{id}/actions/{id}/undo` | POST | Bearer | Action must be reversible and within 30-minute window |
| `/memory/{id}` | DELETE | Bearer | Hard delete; user ownership verified |
| `/ledger` | GET | Bearer | Read-only append-only log; user-isolated |

---

## 15. Standard Error Messages Table

| Error Code | HTTP Status | Standard Human Message |
|---|---|---|
| `VALIDATION_ERROR` | 422 | The request payload failed schema validation. |
| `INVALID_CREDENTIALS` | 401 | Invalid email or password. |
| `TOKEN_REUSE_DETECTED` | 401 | Security alert: Refresh token reuse detected. Session revoked. |
| `NOT_FOUND` | 404 | The requested resource was not found. |
| `DECISION_TOO_LATE` | 409 | Decisions cannot be recorded for actions already executing or completed. |
| `NOT_APPROVED` | 409 | Action execution denied: No recorded approval decision found. |
| `UNDO_EXPIRED` | 409 | The 30-minute window to undo this action has expired. |
| `RATE_LIMIT_EXCEEDED` | 429 | Rate limit exceeded. Please try again shortly. |
| `PROVIDER_UNAVAILABLE` | 502 | Reasoning service is currently unreachable; degraded mode active. |

---

## 16. API Workflow Execution Sequence

```
Client                             API Server                         Database / Engine
  │                                    │                                      │
  │─── POST /runs {goal_text} ────────>│                                      │
  │<── 202 Accepted {run_id} ──────────│                                      │
  │                                    │─── Initialize RunState ─────────────>│
  │─── GET /runs/{id}/stream (SSE) ───>│                                      │
  │<── [stage.started: interpret] ─────│                                      │
  │<── [stage.started: retrieve] ──────│                                      │
  │<── [evidence.found: item_1] ───────│                                      │
  │<── [plan.ready] ───────────────────│                                      │
  │                                    │                                      │
  │─── POST /runs/{id}/decisions ─────>│                                      │
  │<── 200 OK {recorded: 2} ───────────│─── Freeze evidence & store decision >│
  │                                    │                                      │
  │─── POST /runs/{id}/execute ───────>│                                      │
  │<── 202 Accepted {status:executing}─│─── Verify server-side approval ────>│
  │                                    │─── Execute actions via Connector ───>│
  │<── [action.status: done] ──────────│                                      │
  │<── [run.completed] ────────────────│                                      │
```

---

## 17. API Endpoint Summary Table

| Category | Method | Path | Purpose |
|---|---|---|---|
| Auth | POST | `/auth/register` | Register new user account |
| Auth | POST | `/auth/login` | Authenticate user and issue tokens |
| Auth | POST | `/auth/refresh` | Rotate access and refresh tokens |
| Auth | POST | `/auth/logout` | Revoke active token family |
| Auth | GET | `/auth/me` | Retrieve authenticated user profile |
| Workspace | GET | `/workspace/summary` | Fetch fast home overview & attention list |
| Workspace | GET | `/workspace/items/{id}` | Fetch detailed workspace source item |
| Runs | POST | `/runs` | Submit goal and initiate 8-stage pipeline |
| Runs | GET | `/runs` | List paginated user goal runs |
| Runs | GET | `/runs/{id}` | Fetch authoritative full RunState |
| Runs | GET | `/runs/{id}/stream` | Subscribe to real-time SSE stage events |
| Runs | POST | `/runs/{id}/cancel` | Cancel in-flight goal run |
| Approval | POST | `/runs/{id}/decisions` | Record batch action decisions |
| Execution | POST | `/runs/{id}/execute` | Execute server-approved actions |
| Execution | POST | `/runs/{id}/actions/{id}/undo` | Revert reversible action |
| Memory | GET | `/memory` | Fetch Standing Decisions and learned rules |
| Memory | DELETE | `/memory/{id}` | Immediately delete memory entry |
| Memory | POST | `/memory/standing-decisions` | Accept Standing Decision rule offer |
| Memory | DELETE | `/memory/standing-decisions/{id}` | Revoke active Standing Decision rule |
| Ledger | GET | `/ledger` | Query append-only audit trail |
| System | GET | `/system/health` | System health check |
| System | GET | `/system/providers` | Provider key pool status (Debug mode) |

---

## 18. Conclusion
The Praxis REST API provides a complete, secure, and performant backend interface for goal-driven AI workspace operations. By combining short-lived in-memory JWTs, HTTP-only refresh cookies, server-validated action execution guards, SSE event streaming, and immutable audit logging, the API guarantees total security, reliability, and transparency.
