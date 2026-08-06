# Demo User Workflow — The Complete Walkthrough

**Read this regardless of your role.** Every presenter should understand every step, not just their own, so any team member can cover for another mid-demo if something goes sideways.

This document describes what **actually happens** in the implemented system — every claim below is drawn from `backend/app/runtime/`, `backend/app/api/v1/`, and `frontend/src/features/`. Nothing here is aspirational.

**Recommended demo goal:** *"Get me ready for tomorrow's Northwind review"* (or the pre-filled version from the "Northwind Q3 Review" attention card). This goal reliably exercises the seeded workspace's planted storyline — an unfulfilled pricing commitment to Ravi Menon, a pricing document that exists but was never shared, and a review meeting tomorrow whose agenda depends on both.

---

## Step 1 — Application launch

**Click:** Open the app at `http://localhost:5173`.
**Internally:** The React app boots and immediately calls `POST /auth/refresh` in the background, attempting to restore a session from the `HttpOnly` cookie — the access token itself is never persisted client-side (memory only).
**On screen:** Either the sign-in screen, or — if a valid session cookie exists — a direct landing on the Workspace.
**Explain to judges:** "The access token lives only in memory. If we reload right now, it's gone — the app silently re-authenticates from a cookie the browser never lets JavaScript touch."
**Expected output:** Sign-in form, or Workspace home.
**Judges may ask:** *"Why not just keep the user logged in with local storage?"* → *"Because local storage is readable by any injected script. Memory-only access tokens close that attack surface."*

---

## Step 2 — Login

**Click:** Enter email and password, click "Sign in."
**Internally:** `POST /auth/login` verifies the Argon2id password hash, issues a 10-minute JWT access token, and sets a rotating `HttpOnly` refresh cookie scoped to `/api/v1/auth`.
**On screen:** Brief loading state, then redirect to Workspace.
**Explain:** "Passwords are hashed with Argon2id — never stored in plain text, never returned by any endpoint."
**Expected output:** Landing on the Workspace home, signed in.
**Judges may ask:** *"What if someone steals the refresh cookie?"* → *"It rotates on every use. Replaying an already-used one revokes the entire session family immediately."*

---

## Step 3 — Workspace

**Click:** Nothing yet — just observe.
**Internally:** `GET /workspace/summary` runs — a single query, no model call, target under 80ms.
**On screen:** A greeting, the goal bar, and the "Needs You" attention section.
**Explain:** "This whole screen is deterministic. No AI reasoning happens to build this page."
**Expected output:** Personalized greeting, populated attention list, empty "In Flight" and "Recent" sections on a fresh account.

---

## Step 4 — Attention cards

**Click:** Click the "Northwind Q3 Review has an unresolved agenda item" card.
**Internally:** These three cards are computed by rules walking the entity graph — e.g., an upcoming meeting whose linked document was never shared, or an email making a commitment with no reply on the same thread within the retrieval window.
**On screen:** The goal bar pre-fills with a suggested phrasing. Nothing executes yet.
**Explain:** "Praxis noticed this without being asked — and it still won't act until I say go."
**Expected output:** Goal bar populated with text like *"Prepare for Northwind Q3 Review"*.
**Judges may ask:** *"Could this scale to hundreds of workspace items?"* → *"The rules run once per page load over indexed queries — this is designed for responsiveness, not for scanning unbounded data live."*

---

## Step 5 — Goal creation

**Click:** Press Enter (or click submit) on the goal bar.
**Internally:** `POST /runs` creates a `Run` row (`status: running`, `stage: interpret`) and returns in well under a second — before any model call happens. A background task then begins the pipeline.
**On screen:** Immediate navigation to `/run/:id`. The Orchestrating phase begins: narrated progress lines.
**Explain:** "Notice how fast that navigation was — the run is created and the page is live before any AI reasoning has even started."
**Expected output:** URL changes to `/run/{run_id}`; "Reading your goal" narration line appears within roughly a second.

---

## Step 6 — Runtime execution begins (Orchestrating phase)

**Click:** Nothing — observe the SSE-driven narration.
**Internally:** The frontend opens a live event stream (`GET /runs/{id}/stream`) using `fetch()` + `ReadableStream` — deliberately not the browser's built-in `EventSource`, so the connection can carry a normal `Authorization` header instead of leaking a token into the URL.
**On screen:** Stage lines appearing and completing in order, with a live checkmark animation.
**Explain:** "This is a genuine live stream from the backend, not a fake loading animation — each line corresponds to a real stage finishing."

---

## Step 7 — Interpret 🧠

**Internally:** The goal text is sent to Gemini with a strict JSON schema, asking only for structured understanding — intent, referenced entities, deliverables, ambiguities. No planning happens here.
**On screen:** "Reading your goal" completes with a checkmark.
**Explain:** "This is model call number one of exactly three in the whole pipeline."
**Expected output:** A structured goal internally; visible later as the "assumptions" listed in the Brief.
**Judges may ask:** *"What if the model call fails here?"* → *"It falls back to keyword extraction and says so honestly in the brief — the run never just dies."*

---

## Step 8 — Retrieve ⚙

**Internally:** No model call. A scoring function ranks connected workspace items by entity overlap, recency, keyword match, participant overlap, and thread continuity — then expands two hops across the entity graph, which is how it can surface a document sharing zero keywords with the goal, purely because it's linked to the same project.
**On screen:** Evidence chips fading in one at a time — real item titles from the workspace.
**Explain:** "Every chip you see appearing is a real piece of context it just found — and this whole stage cost zero AI calls."

---

## Step 9 — Plan 🧠

**Internally:** Model call number two. Given the structured goal, the retrieved context, and the connector's actual supported action kinds, Gemini returns a set of claims (each requiring a citation) and proposed actions — never inventing an action kind the connector can't execute.
**On screen:** "Building a plan" completes.
**Explain:** "The model is explicitly told what kinds of actions actually exist in this system — it physically cannot propose something we can't execute."

---

## Step 10 — Ground ⚙ — the trust gate

**Internally:** No model call. Every citation in every claim is checked against what was actually retrieved. Unresolvable ones are stripped and the claim is demoted to `unverified` — never silently deleted. Reversibility comes from the connector's capability manifest, never the model. Confidence is computed from real signals (source count, recency, citation validity, standing-decision conflict), never self-reported by the model.
**On screen:** "Checking every claim against its source" completes; the Brief and Action Deck render.
**Explain:** "This is the single most important stage in the product. It's why nothing you're about to read is presented as fact without proof."
**Judges may ask:** *"What if the model hallucinates a source?"* → Click a claim's footnote to show the real evidence drawer, or point at a greyed unverified claim if one is present.

---

## Step 11 — Approval 👤

**Click:** Review the Brief on the left, the Action Deck on the right. Click a footnote to open the evidence drawer. Click "Approve," "Edit," "Reject," or "Later" on each action card.
**Internally:** `POST /runs/{id}/decisions` records each verdict with the evidence frozen exactly as it appeared at decision time. Nothing executes yet.
**On screen:** Cards visibly change state ("Approved" / "Declined") as decisions are recorded.
**Explain:** "This is the only point in the entire lifecycle where a human is required. Everything before this proposes; nothing after this happens without what you just clicked."
**Expected output:** Once at least one action is approved and none remain undecided, an "Execute" button appears.

---

## Step 12 — Execute ⚙

**Click:** Click "Execute."
**Internally:** `POST /runs/{id}/execute` re-reads the stored decision for every targeted action from the database before doing anything — if any lack a stored approval, it raises `ApprovalViolationError` and refuses. This check exists specifically so that calling the API directly, bypassing the UI, still can't execute an unapproved action.
**On screen:** Cards transition in place through a running indicator to "Done" (or "Failed").
**Explain:** "The executor makes zero model calls. It cannot improvise — it only does exactly what was approved."

---

## Step 13 — Verify ⚙

**Internally:** No model call. Each execution's own reported outcome is checked and marked `verified` or `unverified` before the card settles into its final state.
**On screen:** Final "Done" status with a small verification indicator.
**Explain:** "Even after execution, the system double-checks the result actually matches what it expected."

---

## Step 14 — Learn 🧠 → 👤

**Internally:** Model call number three — but only if a deterministic pattern was just detected: the same kind of action rejected twice in a row for this user, with no existing rule already covering it. The model's *only* job is phrasing the offer sentence in plain English; the decision of *whether* to offer, and *what* the rule enforces, is entirely deterministic code.
**On screen:** If triggered, a card appears: a plain-English question ending "Make it a rule?" / "Just this once."
**Explain:** "Notice this doesn't happen every time — only after a real repeated pattern. And even then, it only phrases a sentence; it never decides anything on its own."
**Note for presenters:** This may not trigger organically within a single fresh demo run — see `DEMO_TEST_CASES.md` for how to pre-seed the pattern before presenting, or fall back to showing an existing entry in `/memory`.

---

## Step 15 — Standing Decision

**Click:** "Make it a rule."
**Internally:** `POST /memory/standing-decisions` creates a `StandingDecision` row tied to the specific action kind and condition, with an `effect` of `suppress` — future plans matching that pattern are filtered out at the Ground stage, and the Brief states plainly when a rule suppressed something.
**On screen:** The offer card disappears; the rule is now active.
**Explain:** "This is the feature that makes Praxis ask you less over time instead of asking the same question forever."

---

## Step 16 — Memory

**Click:** Navigate to `/memory`.
**Internally:** `GET /memory` returns active Standing Decisions and learned facts for this user only.
**On screen:** A plain-English list of rules, each with a "Revoke" button.
**Explain:** "Every rule here is something you can delete instantly, permanently, no confirmation dialog. Memory you can't control isn't assistance — it's surveillance."
**Expected output:** The rule from Step 15 appears in the list.

---

## Step 17 — Ledger

**Click:** Navigate to `/ledger`.
**Internally:** `GET /ledger` returns every decision ever made by this user, joined with its execution outcome, ordered newest-first — read-only, no write endpoint exists for this resource at all.
**On screen:** A list of past decisions, each with the verdict, the goal it came from, the execution status, and (if reversible) the undo window.
**Explain:** "This can never be edited or deleted. If someone asks 'why did this happen' six months from now, this page has the answer, with the evidence exactly as it looked at decision time — not today's evidence retroactively applied."

---

## Step 18 — Undo

**Click:** Return to the completed run; click "Undo ⟲" on a reversible, executed action.
**Internally:** `POST /runs/{id}/actions/{action_id}/undo` validates the undo token hasn't expired, calls the connector's undo capability, and marks the execution `undone`.
**On screen:** The card updates from "Done" to "Undone"; the undo link disappears.
**Explain:** "That undo token came from the connector at execution time — it's a real capability, not an inference about what 'probably' reverses the action."
**Judges may ask:** *"What about the irreversible action — can that be undone?"* → *"No — and it was never offered an undo option in the first place, and it couldn't be bulk-approved earlier either. That's enforced, not just a UI convention."*

---

## Step 19 — Final result

**Click:** Nothing — observe the Outcome summary.
**Internally:** The run's final state (`done` or `closed`) is persisted; the "what changed" summary counts actions by final status.
**On screen:** A quiet completion badge — "2 done · 1 declined · 0 failed" — with no celebratory animation.
**Explain:** "We deliberately didn't add a confetti animation here. The whole point of this product is that this was routine work that shouldn't have needed you. Celebrating that would undercut the thesis."
**Expected output:** Final counts matching exactly what was approved, executed, and declined during the walkthrough.

---

## Quick reference — what's AI and what isn't, across all 19 steps

| Steps | AI involved? |
|---|---|
| 1–6, 8, 10, 12, 13, 16–19 | **No.** Deterministic code only. |
| 7 (Interpret), 9 (Plan) | **Yes.** One model call each. |
| 14 (Learn) | **Conditionally.** One model call, only if a pattern was already detected deterministically. |

This table is one of the strongest things any presenter can put in front of a technical judge — it's precise, verifiable, and immediately distinguishes Praxis from a thin LLM wrapper.
