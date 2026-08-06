# Demo Test Cases

**Purpose:** practical, manual run-throughs against the live application — rehearse every one of these at least once before presenting. These are distinct from the automated test suite (`docs/submission/Praxis_Test_Cases.md`, TC-001–TC-040, run via `pytest`); these are for **humans clicking the real app**, and each is cross-referenced to the automated test that already proves the underlying behavior.

**Preconditions common to all cases below, unless stated otherwise:**
- Backend running on `http://127.0.0.1:8000`, frontend on `http://localhost:5173`
- `backend/.env` contains at least one working `GEMINI_API_KEY_n`
- `GET /api/v1/system/health` returns `"provider":"ok"`
- A test account exists (register once if needed)

---

## DEMO-TC-01 — Login

| Field | Detail |
|---|---|
| **Objective** | Prove authentication works end to end with a real account. |
| **Preconditions** | Account already registered. |
| **Steps** | 1. Open `http://localhost:5173`. 2. Enter email + password. 3. Click "Sign in." |
| **Expected Result** | Redirect to Workspace home within ~1s; greeting shows the account's display name; header shows the active connector label ("Demo Workspace"). |
| **Presenter responsible** | Sree Hasini |
| **Automated coverage** | TC-006 (login), TC-003 (register, if demoing fresh account) |

---

## DEMO-TC-02 — Session persists across reload

| Field | Detail |
|---|---|
| **Objective** | Prove the memory-only access token model doesn't break normal usage. |
| **Preconditions** | Signed in from DEMO-TC-01. |
| **Steps** | 1. Reload the browser tab (F5). |
| **Expected Result** | Still signed in — the app silently re-authenticates via the `HttpOnly` refresh cookie; no visible flash of the sign-in page. |
| **Presenter responsible** | Sree Hasini (backup: Sajida, for the security explanation) |
| **Automated coverage** | TC-008 (refresh rotation) |

---

## DEMO-TC-03 — Create a goal from an attention card

| Field | Detail |
|---|---|
| **Objective** | Show the recommended, most reliable demo path. |
| **Preconditions** | Signed in; workspace already seeded (happens automatically on first login). |
| **Steps** | 1. Click the "Northwind Q3 Review has an unresolved agenda item" card. 2. Confirm the goal bar pre-fills. 3. Press Enter. |
| **Expected Result** | Navigation to `/run/:id` in under 300ms; Orchestrating phase begins immediately. |
| **Presenter responsible** | Sree Hasini |
| **Automated coverage** | TC-010 (workspace summary) for the attention list itself |

---

## DEMO-TC-04 — Full runtime pipeline with a real model

| Field | Detail |
|---|---|
| **Objective** | Prove Interpret → Retrieve → Plan → Ground genuinely run against the live Gemini API, not a canned response. |
| **Preconditions** | DEMO-TC-03 just submitted; provider status is `"ok"`. |
| **Steps** | 1. Watch the narration lines complete in order. 2. Watch evidence chips appear. 3. Wait for the Brief and Action Deck to render (typically 5–15 seconds with a real model). |
| **Expected Result** | No "degraded" banner; claims cite real evidence with working footnote links; at least one proposed action appears with a computed confidence percentage. |
| **Presenter responsible** | Sajida |
| **Automated coverage** | TC-023–TC-028 (Interpret, Retrieve, Ground) |
| **If it fails** | If a "Praxis couldn't build a full plan this time" banner appears, the run degraded — check `GET /system/providers` for key health before the next attempt. Rehearse this fallback explanation once so it isn't a surprise. |

---

## DEMO-TC-05 — Open evidence from a footnote

| Field | Detail |
|---|---|
| **Objective** | Prove citations are real, clickable, verifiable artifacts. |
| **Preconditions** | DEMO-TC-04 complete; Brief is visible. |
| **Steps** | 1. Click any footnote number next to a claim. |
| **Expected Result** | A drawer opens on the right showing the real source item — title, timestamp, and body content matching the claim. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-011 (fetch workspace item) |

---

## DEMO-TC-06 — Approve an action

| Field | Detail |
|---|---|
| **Objective** | Show the core "human decides" interaction. |
| **Preconditions** | Action Deck visible with at least one proposed action. |
| **Steps** | 1. Click "Approve" on a reversible action card. |
| **Expected Result** | Card updates to an "Approved" badge; the Approve/Edit/Reject/Later buttons disappear for that card. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-030 (full pipeline), decision recording covered by `test_engine_pipeline.py` |

---

## DEMO-TC-07 — Reject an action

| Field | Detail |
|---|---|
| **Objective** | Show rejection is a first-class outcome, not an error state. |
| **Preconditions** | Action Deck visible with a second action available. |
| **Steps** | 1. Click "Reject" on another action card. |
| **Expected Result** | Card dims and shows a "Declined" badge; the card is never removed from view — it stays visible as part of the record. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | Covered by the sequential-decisions regression test in `test_engine_pipeline.py` (confirms a reject never strands a separately-approved action). |

---

## DEMO-TC-08 — Bulk-approve, and the irreversible exception

| Field | Detail |
|---|---|
| **Objective** | Demonstrate that irreversible actions can never be bulk-approved — enforced server-side. |
| **Preconditions** | A run with at least one reversible and one irreversible proposed action (the seeded workspace can produce a `delete_thread`-kind action for some goals; if none appears naturally, mention this rule verbally instead of forcing it). |
| **Steps** | 1. Click "Approve all reversible." |
| **Expected Result** | All reversible actions approve at once; any irreversible action is explicitly excluded and a note states how many actions "need you individually." |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | Ground stage reversibility test in `test_ground.py`; the exclusion rule is enforced in `record_decisions`. |

---

## DEMO-TC-09 — Execute approved actions

| Field | Detail |
|---|---|
| **Objective** | Prove execution only happens after approval, and only for approved items. |
| **Preconditions** | At least one action approved, none left undecided. |
| **Steps** | 1. Click "Execute." |
| **Expected Result** | Approved cards transition through a running state to "Done"; the rejected card from DEMO-TC-07 remains untouched at "Declined." |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-032 (server-side execution approval guard) |

---

## DEMO-TC-10 — Undo a reversible action

| Field | Detail |
|---|---|
| **Objective** | Prove undo is a real, working capability. |
| **Preconditions** | A `time_boxed` or `reversible` action just executed in DEMO-TC-09. |
| **Steps** | 1. Click "Undo ⟲" on the completed card. |
| **Expected Result** | Card updates to "Undone"; the undo link disappears; the outcome summary count updates accordingly. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-033 (reversible execution & undo) |

---

## DEMO-TC-11 — Standing Decision creation (pre-seeded, recommended path)

| Field | Detail |
|---|---|
| **Objective** | Show the Learn stage offering a rule after a genuine repeated pattern — reliably, without depending on live model randomness during the actual presentation. |
| **Preconditions** | **Rehearse this the day before:** submit two separate goals that each propose the same action kind (e.g., two runs that each suggest a `create_task` or `create_note` action), and reject that action both times. This seeds the pattern in the database ahead of time. |
| **Steps** | 1. During rehearsal: reject the same action kind twice across two runs. 2. Confirm a Learning card appears on the second run's outcome (may require a page reload if the offer was generated by a background task after closing). 3. On presentation day, either let it re-trigger naturally, or simply show the resulting entry already sitting in `/memory`. |
| **Expected Result** | A plain-English suppression question appears (e.g., *"You've declined task creation twice. Stop proposing create tasks?"*), phrased as a **stop/suppress** question — never as an "always allow" question. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-034 (pattern detection); dedicated regression tests in `test_learn.py` specifically verify the offer is always phrased as a suppression. |
| **If it doesn't trigger live** | Fall back to DEMO-TC-12 and simply narrate the mechanism — don't force it. |

---

## DEMO-TC-12 — Memory page

| Field | Detail |
|---|---|
| **Objective** | Show learned rules are visible and revocable. |
| **Preconditions** | At least one Standing Decision exists (from DEMO-TC-11, current or prior session). |
| **Steps** | 1. Navigate to `/memory`. |
| **Expected Result** | Standing Decisions listed in plain English, each with a "Revoke" button; "What I've learned" section if any learned facts exist. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-035 (fetch & delete standing decision) |

---

## DEMO-TC-13 — Ledger page

| Field | Detail |
|---|---|
| **Objective** | Show the permanent, append-only audit trail. |
| **Preconditions** | At least a few decisions made across prior test cases. |
| **Steps** | 1. Navigate to `/ledger`. |
| **Expected Result** | Every decision listed newest-first, each with its verdict, goal, and execution status; approved/executed/undone items all correctly reflected. |
| **Presenter responsible** | Bhavesh |
| **Automated coverage** | TC-036 (ledger query & evidence snapshot) |

---

## DEMO-TC-14 — Provider health check

| Field | Detail |
|---|---|
| **Objective** | Confirm — before presenting — that the real Gemini provider is reachable. |
| **Preconditions** | `PRAXIS_DEBUG=true` in `backend/.env` (default for local dev). |
| **Steps** | Run in PowerShell: `Invoke-RestMethod http://127.0.0.1:8000/api/v1/system/health` |
| **Expected Result** | `"provider":"ok"`. If `"degraded"`, do not start presenting yet — check keys first. |
| **Presenter responsible** | Sajida (pre-demo check), whole team should know this command |
| **Automated coverage** | TC-001 (health endpoint) |

---

## DEMO-TC-15 — API key rotation (if demonstrable)

| Field | Detail |
|---|---|
| **Objective** | Show multiple keys are discovered and actually used in rotation. |
| **Preconditions** | `backend/.env` has 2+ `GEMINI_API_KEY_n` values; signed-in access token available. |
| **Steps** | 1. Log in and copy the access token from the network tab, or use the PowerShell snippet below. 2. Call `GET /api/v1/system/providers` with the bearer token. 3. Submit one or two goals. 4. Call the same endpoint again. |
| **Expected Result** | The `keys` array shows multiple healthy keys with individually incrementing `requests` counts, proving round-robin rotation rather than one key doing all the work. |
| **Presenter responsible** | Sajida |
| **Automated coverage** | TC-014, TC-016, TC-017, TC-018, TC-020 (round-robin, cooldown, backoff, discovery) |
| **Command** | ```powershell`n$token = (Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/v1/auth/login -ContentType "application/json" -Body '{"email":"YOUR_EMAIL","password":"YOUR_PASSWORD"}').access_token`nInvoke-RestMethod http://127.0.0.1:8000/api/v1/system/providers -Headers @{ Authorization = "Bearer $token" } | ConvertTo-Json -Depth 5`n``` |
| **Note** | This is best shown as a **before/after JSON comparison**, not live-narrated request-by-request — prepare both snapshots ahead of time if this is going in the actual presentation rather than just Q&A backup. |

---

## Rehearsal checklist — run this exact sequence once, start to finish, the day before presenting

1. DEMO-TC-01 → DEMO-TC-03 → DEMO-TC-04 → DEMO-TC-05
2. DEMO-TC-06, DEMO-TC-07 (approve one, reject one, on the *same* run)
3. DEMO-TC-09 → DEMO-TC-10
4. DEMO-TC-12 → DEMO-TC-13
5. DEMO-TC-14 (confirm provider health before stopping)

If every step above completes without a manual fix, the app is presentation-ready. If DEMO-TC-11 (Standing Decision) hasn't triggered naturally by rehearsal time, seed it deliberately per its own instructions so it's ready by presentation day.
