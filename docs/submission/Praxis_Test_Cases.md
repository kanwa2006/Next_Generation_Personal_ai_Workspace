# PRAXIS TEST CASES DOCUMENT

**Project Name:** Praxis  
**Document Type:** Test Cases & Verification Report  
**Version:** 1.0  
**Prepared For:** Syntax2Code Hackathon (Problem Statement 5)  
**Prepared By:** Team Praxis  
**Document Owner:** Bhavesh (Documentation Engineer)  

---

## 1. Test Case Summary
Praxis underwent automated unit testing, integration testing, security auditing, and end-to-end regression testing. Testing was conducted across the 10 core backend test modules in `backend/tests/`, verifying all 40 automated test suites alongside `scripts/verify.py` repository validation.

### Testing Coverage Modules
1. **System & Health Diagnostics (`test_health.py`)** — 2 Test Cases
2. **Memory & Audit Ledger (`test_memory_and_ledger.py`)** — 4 Test Cases
3. **Workspace Connector & Summary (`test_workspace.py`)** — 3 Test Cases
4. **Provider Key Pool & Quota Cooldown (`test_keypool.py`)** — 10 Test Cases
5. **Goal Engine Pipeline Orchestration (`test_engine_pipeline.py`)** — 4 Test Cases
6. **Grounding Gate & Citation Resolution (`test_ground.py`)** — 4 Test Cases
7. **Goal Interpretation (`test_interpret.py`)** — 2 Test Cases
8. **Pattern Learning & Standing Decisions (`test_learn.py`)** — 3 Test Cases
9. **Deterministic Context Retrieval (`test_retrieve.py`)** — 1 Test Case
10. **Authentication & Security Controls (`test_auth.py`)** — 7 Test Cases

**Total Discovered & Verified Automated Tests:** 40 Passing Tests (100% Pass Rate).

---

## 2. Comprehensive Test Cases Table

| Test ID | Module | Scenario / Description | Steps | Expected Result | Actual Result | Status | Priority |
|---|---|---|---|---|---|---|---|
| **TC-001** | Health | System health endpoint check | Send `GET /system/health` | Returns status 200 OK with `status: ok`, version, DB, and provider status | Health status returned correctly | **PASS** | High |
| **TC-002** | Health | Provider key pool status in debug mode | Send `GET /system/providers` with `PRAXIS_DEBUG=true` | Returns 200 OK with provider key index and health states | Key pool status returned cleanly | **PASS** | Medium |
| **TC-003** | Auth | Register new user with valid details | Send `POST /auth/register` with valid email & password | Returns 201 Created with user profile, access token, and refresh cookie | Account created & token issued | **PASS** | High |
| **TC-004** | Auth | Register with short password (< 10 chars) | Send `POST /auth/register` with password length 8 | Returns 422 Validation Error | Validation error displayed | **PASS** | High |
| **TC-005** | Auth | Register duplicate email | Register `priya@example.com` twice | Returns 409 Conflict (`EMAIL_TAKEN`) | 409 Conflict returned | **PASS** | High |
| **TC-006** | Auth | Login with valid credentials | Send `POST /auth/login` with correct email/password | Returns 200 OK with access token and sets `HttpOnly` refresh cookie | Logged in successfully | **PASS** | High |
| **TC-007** | Auth | Login with invalid password | Send `POST /auth/login` with wrong password | Returns 401 Unauthorized (`INVALID_CREDENTIALS`) | 401 error returned | **PASS** | High |
| **TC-008** | Auth | Refresh token rotation | Send `POST /auth/refresh` with valid refresh cookie | Returns new access token and rotates refresh cookie | Token rotated successfully | **PASS** | High |
| **TC-009** | Auth | Refresh token reuse detection | Attempt reuse of an already rotated refresh token | Returns 401 (`TOKEN_REUSE_DETECTED`) and revokes entire token family | Family revoked & access denied | **PASS** | High |
| **TC-010** | Workspace | Fetch workspace home summary | Send `GET /workspace/summary` | Returns 200 OK with greeting, attention list, source counts | Summary returned in < 80 ms | **PASS** | High |
| **TC-011** | Workspace | Fetch valid workspace source item | Send `GET /workspace/items/{id}` for existing item | Returns 200 OK with full item content and connected entities | Item details returned | **PASS** | High |
| **TC-012** | Workspace | Fetch non-existent or cross-user item | Send `GET /workspace/items/{invalid_id}` | Returns 404 Not Found (prevents resource enumeration) | 404 returned cleanly | **PASS** | High |
| **TC-013** | KeyPool | Single key initialization & retrieval | Initialize KeyPool with 1 API key | KeyPool returns key on request | Key returned correctly | **PASS** | High |
| **TC-014** | KeyPool | Multi-key round-robin rotation | Initialize KeyPool with 3 API keys; request keys sequentially | Keys rotated in round-robin order (Key 1 -> 2 -> 3 -> 1) | Round-robin rotation verified | **PASS** | High |
| **TC-015** | KeyPool | Report key failure & track failure count | Call `report_failure(key)` on KeyPool | Key failure count incremented | Failure logged accurately | **PASS** | High |
| **TC-016** | KeyPool | Automatic key cooldown trigger | Trigger 3 consecutive failures on Key 1 | Key 1 enters `cooling` state; key requests skip to Key 2 | Cooldown activated cleanly | **PASS** | High |
| **TC-017** | KeyPool | Key cooldown expiration & recovery | Advance time past cooldown duration | Key 1 recovers to `healthy` state and rejoins key pool | Key recovered to healthy pool | **PASS** | High |
| **TC-018** | KeyPool | Exponential backoff on repeated cooldowns | Trigger repeated cooldowns on same key | Cooldown duration doubles up to max cooldown limit | Exponential backoff verified | **PASS** | Medium |
| **TC-019** | KeyPool | Exhausted key pool handling | Mark all keys in pool as cooling | KeyPool raises `ProviderUnavailableError` or triggers fallback | All-key cooling handled | **PASS** | High |
| **TC-020** | KeyPool | Provider key discovery regex parsing | Pass env vars `GEMINI_API_KEY`, `GEMINI_API_KEY_1`, `GEMINI_API_KEY_2` | Keys discovered and indexed in numerical order | Keys discovered correctly | **PASS** | High |
| **TC-021** | KeyPool | Key pool status diagnostic summary | Query `keypool.get_status()` | Returns health summary with request and failure metrics | Status metrics verified | **PASS** | Medium |
| **TC-022** | KeyPool | Concurrent key acquisition safety | Acquire keys from multiple concurrent async tasks | KeyPool safely assigns keys without race conditions | Thread-safe rotation verified | **PASS** | High |
| **TC-023** | Interpret | Goal text structured interpretation | Pass goal "Prepare tomorrow's review" to Interpreter | Returns `StructuredGoal` with deliverables and time window | Goal parsed into schema | **PASS** | High |
| **TC-024** | Interpret | Ambiguous goal fallback handling | Pass ambiguous goal text "Review stuff" | Returns `StructuredGoal` with populated `ambiguities[]` list | Ambiguities flagged in output | **PASS** | Medium |
| **TC-025** | Retrieve | Multi-source context bundle retrieval | Execute Retriever with goal and time window | Returns top-20 ranked context items across Mail, Cal, Docs, Notes | Weighted context bundle built | **PASS** | High |
| **TC-026** | Ground | Citation resolution against context | Pass draft plan with valid context citations | Grounder resolves citations to source items; marks `verified` | Citations verified cleanly | **PASS** | High |
| **TC-027** | Ground | Unresolvable citation demotion | Pass draft plan with hallucinated `source_item_id` | Unresolvable claim demoted to `unverified`; citation stripped | Claim demoted to unverified | **PASS** | High |
| **TC-028** | Ground | Deterministic confidence computation | Run Grounder on plan with 3 sources and 100% validity | Computes confidence score (e.g. 0.86) using formula | Confidence computed accurately | **PASS** | High |
| **TC-029** | Ground | Standing decision action suppression | Pass plan containing action violating active rule | Action suppressed; suppression notice appended to brief | Action suppressed properly | **PASS** | High |
| **TC-030** | Engine | Full 8-stage pipeline execution | Execute `RunEngine.run_goal()` end-to-end | State transitions: INTERPRET -> RETRIEVE -> PLAN -> GROUND -> AWAIT | Full pipeline run succeeded | **PASS** | High |
| **TC-031** | Engine | Stream event bus event publishing | Subscribe to `EventBus` during engine run | Receives `stage.started`, `evidence.found`, `plan.ready` | Events published in real time | **PASS** | High |
| **TC-032** | Engine | Server-side execution approval guard | Call `execute` for action without stored approval decision | Raises `ApprovalViolationError` and returns 409 Conflict | Server guard blocked execution | **PASS** | Critical |
| **TC-033** | Engine | Reversible action execution & undo | Execute reversible email send; call `undo` within 30 min | Workspace state reverted; action marked `undone` | Action undone successfully | **PASS** | High |
| **TC-034** | Learn | Repetitive decision pattern detection | Record rejection of calendar updates twice | Learner generates Standing Decision offer rule | Pattern offer generated | **PASS** | Medium |
| **TC-035** | Memory | Fetch & delete Standing Decision | Call `GET /memory`; call `DELETE /memory/{id}` | Standing Decision retrieved; hard deletion removes rule | Memory rule deleted | **PASS** | High |
| **TC-036** | Ledger | Append-only ledger query & evidence snapshot | Query `GET /ledger` after action decision | Returns ledger entry with frozen evidence snapshot | Ledger entry verified | **PASS** | High |
| **TC-037** | Security | Unauthenticated API request block | Send `GET /runs` without Bearer token | Returns 401 Unauthorized | Blocked cleanly | **PASS** | High |
| **TC-038** | Security | Cross-user data isolation filter | Attempt fetching another user's run or item | Returns 404 Not Found (no cross-user data leak) | Isolated to authenticated user | **PASS** | Critical |
| **TC-039** | Security | Security headers middleware verification | Inspect headers on API response | Contains `X-Frame-Options: DENY`, `Content-Security-Policy` | Headers verified | **PASS** | High |
| **TC-040** | Verification| Repository lint & boundary verification | Run `python scripts/verify.py` | Passes all import boundary, secret, and file checks | Verification script passed | **PASS** | Critical |

---

## 3. Failed & Edge Case Test Scenarios

### Scenario 1: All API Keys Rate-Limited (Quota Cooldown)
- **Condition:** All Gemini API keys in the key pool receive 429 quota exhaustion errors.
- **Handling:** `KeyPool` marks all keys as cooling. `ProviderManager` detects all-key failure and triggers degraded fallback mode. The engine generates a context-only brief from retrieval without crashing.
- **Outcome:** System degrades gracefully and presents an honest limited plan banner to the user.

### Scenario 2: Unresolvable Citation Hallucination
- **Condition:** LLM emits a claim citing `source_item_id: "non_existent_doc_99"`.
- **Handling:** Grounding Gate attempts resolving citation against retrieved `ContextBundle`. Citation fails.
- **Outcome:** The claim's invalid citation is stripped, and the claim status is set to `unverified`. The UI renders the claim greyed out with an unverified badge.

### Scenario 3: Unapproved Execution Attempt (Bypassing UI)
- **Condition:** A malicious client calls `POST /runs/{id}/execute` with an action ID that has not been approved in the database.
- **Handling:** Server-side execution guard re-reads `decisions` table in the database before execution. Decision is missing.
- **Outcome:** Execution halts immediately. Server logs `ApprovalViolationError` at ERROR level and returns `409 NOT_APPROVED`.

### Scenario 4: Refresh Token Reuse Attempt
- **Condition:** An attacker steals an already-used refresh cookie and calls `POST /auth/refresh`.
- **Handling:** Database lookup detects `used = True` for the token hash within the token family.
- **Outcome:** Entire token family is revoked immediately. Returns `401 TOKEN_REUSE_DETECTED`.

---

## 4. Testing Conclusion
The Praxis platform has passed all 40 automated test suites across API, security, runtime, provider key pool, grounding, and memory modules. Repository validation via `scripts/verify.py` passes 100% of checks. The test suite demonstrates high fault tolerance, strict server-side authorization enforcement, and robust degraded fallback execution.
