# Architecture Review & Assumption Challenge

**Status:** Complete — design frozen
**Reviewer role:** Principal Architect / Startup CTO
**Date:** 2026-08-05
**Verdict:** **GO**, with 11 corrections to the supplied brief (listed below)

---

## 1. Executive summary

The supplied planning documents describe a strong product instinct — *stop building chatbots, start building a
coordination layer* — wrapped around several architectural assumptions that would have cost us the hackathon if
implemented literally. This review challenges each of them.

The core thesis survives review intact and is genuinely aligned with the rubric. What changes is **how much of the
system is AI**. The supplied documents implicitly assume that a "workspace operating system" means many AI agents.
The opposite is true: the trustworthy version of this product is **mostly deterministic software with three narrow
reasoning steps inside it**. That single correction improves originality, technical architecture, latency, cost, and
demo reliability simultaneously.

**The one-line version of what we are building:**

> Praxis turns a stated goal into a reviewed, approved, and executed plan — and every approval you give makes the
> next one unnecessary.

---

## 2. Rubric alignment (this drives every decision below)

| Criterion | Weight | What actually scores here | Our lever |
|---|---:|---|---|
| Originality | **30%** | A new *interaction model*, not new features | Brief + Action Deck + **Standing Decisions** |
| Product vision | **25%** | A thesis a judge can repeat after 30 seconds | "The AI proposes. You decide. Your decisions become policy." |
| Technical architecture | **20%** | Boundaries, determinism, failure handling | Deterministic state machine; provider & connector abstraction |
| Practical usefulness | **15%** | Would a real professional trust it Monday morning | Evidence footnotes, blast radius, undo, ledger |
| Presentation | **10%** | One story, four minutes, no dead air | Single-surface Run; scripted demo |

**Bonus criterion** — *"solutions that redefine how users interact with AI rather than simply improving existing
interfaces."* This is where Standing Decisions earns its place. Every other AI product asks you the same question
forever. Ours converts each correction into a visible, editable rule and asks less over time.

---

## 3. The eleven corrections

### C1 — Reject: "the runtime is a team of agents"
**Supplied assumption:** ~10 runtime agents (Goal, Context, Planning, Memory, Decision, Approval, Execution,
Verification, Notification, Learning).

**Challenge:** Naming a deterministic function "an agent" is marketing, and the brief itself forbids marketing
agents. Of those ten responsibilities, **seven require no model at all.** Retrieval is ranking. Approval is a state
machine. Execution is a job runner. Verification is an assertion. Calling them agents adds vocabulary, not
capability — and hands judges a system that is harder to trust and slower to run.

**Decision:** **3 reasoning units** (Interpreter, Planner, Learner) and **5 deterministic services** (Retriever,
Grounder, Approval, Executor, Verifier). We say so plainly in the docs and in the demo. *"Only three steps in this
pipeline talk to a model, and we can tell you exactly which three"* is a stronger technical-architecture answer than
any agent-count. → **ADR-002**

### C2 — Reject: LLM-reported confidence scores
**Supplied assumption:** every recommendation carries a confidence value (implicitly from the model).

**Challenge:** A model asked to rate its own certainty produces a plausible-looking number with no calibration.
Putting that number next to the word "Confidence" in a trust-focused product is worse than showing nothing, because
it *looks* like measurement.

**Decision:** Confidence is **computed deterministically** from signals we control: number of independently citable
sources, recency of those sources, the fraction of the model's citations that resolved to real artifacts, and
whether the action conflicts with an existing Standing Decision. The formula ships in the docs and the UI links to
it. → **ADR-012**

### C3 — Add: citation grounding as a hard gate
**Gap in the supplied brief:** it asks for an "Evidence Panel" but never says what happens when the model cites
something that does not exist.

**Challenge:** "Every recommendation must include evidence" is a promise. Without enforcement it is a *hope*.

**Decision:** New deterministic **GROUND** stage. Every claim the Planner emits must carry a `source_item_id` that
(a) exists and (b) was actually in the retrieved context window. Citations that fail are stripped and the claim is
demoted to `unverified` and visibly marked. Hallucination becomes a rendered UI state instead of a risk. This is
cheap to build and is our single best "technical architecture" talking point. → **ADR-012**

### C4 — Reject: real Google Workspace OAuth as a demo dependency
**Supplied assumption:** connect Gmail / Calendar / Drive.

**Challenge:** Google OAuth for restricted scopes requires app verification; unverified apps are limited to test
users behind a scary consent screen. On hackathon Wi-Fi, with a live audience, a token refresh failure ends the
demo. More importantly the problem statement explicitly says: *"The focus is on improving how work is completed
rather than simply integrating multiple AI APIs."* Integration count is **not** on the rubric.

**Decision:** A `WorkspaceConnector` interface with two implementations. Ship the **`SimulatedConnector`** — a
deterministic, seeded workspace that supports real reads, real writes, and real undo. Actions genuinely mutate that
world, so the completion diff is truthful. `GoogleConnector` is designed against the same interface and gated behind
env vars as post-hackathon work.

**Non-negotiable honesty rule:** the UI labels the data source at all times, and no one on the team ever describes
the demo workspace as live data. We win on the coordination model, not on pretending. → **ADR-006**

### C5 — Correct: model IDs and SDK surface are volatile — treat them as data
**Verified today** against Google's own documentation: the models catalogue lists `gemini-3.5-flash`,
`gemini-3.1-flash-lite`, `gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-2.5-pro`, while the structured-output
and quickstart pages show a different ID (`gemini-3.6-flash`) and a **changed call surface**
(`client.interactions.create(...)` in place of `client.models.generate_content(...)`). Several 2.0-era models are
already shut down.

**Challenge:** Any model name written into business logic is a time bomb. Any SDK call scattered across the codebase
is a refactor waiting to happen.

**Decision:** (a) model chains live only in `.env`; (b) exactly one file touches the vendor SDK; (c) on startup the
provider manager calls `client.models.list()` and logs which configured models are actually reachable, degrading the
chain instead of crashing. We never assume a model exists — we ask. → **ADR-003**

### C6 — Correct: authentication scheme
**Supplied assumption:** "JWT + refresh tokens + HTTP-only cookies where appropriate."

**Challenge:** Ambiguous, and the common reading (access token in `localStorage`) is XSS-exfiltratable.

**Decision:** Access token in **memory only** (never persisted), 10-minute lifetime. Refresh token in an
`HttpOnly; Secure; SameSite=Lax` cookie, rotated on every use, with reuse detection revoking the whole token family.
Argon2id for passwords. Roughly sixty lines of backend cost for a materially defensible security story. → **ADR-004**

### C7 — Correct: SSE transport must not put a token in the URL
**Challenge:** The obvious way to stream is `EventSource`, but it cannot send an `Authorization` header, which
pushes teams toward `?token=...` — leaking credentials into logs, history, and referrers.

**Decision:** Stream over `fetch()` + `ReadableStream`, parsing SSE frames client-side. Normal `Authorization`
header, no token in URL, no WebSocket infrastructure. → **ADR-009**

### C8 — Reject: "Planning / Approval / Execution are separate screens"
**Supplied assumption:** each screen answers exactly one question, therefore each lifecycle stage gets a screen.

**Challenge:** The principle is right; the application is wrong. Plan → approve → execute is **one continuous
decision**. Navigating between three screens forces the user to rebuild context twice and kills demo momentum.

**Decision:** One surface — **the Run** (`/run/:id`) — with phases that transform in place. Left: the Brief
(narrative + footnotes). Right: the Action Deck (decisions). Approving does not navigate; the cards animate into
execution state. This removes two navigation steps from the critical path and is the single biggest "feels
premium" win available to us. → **ADR-010**

### C9 — Reject: a dedicated "Security agent" and a dedicated "Documentation agent"
**Challenge:** An agent that owns no files cannot be held accountable, and a documentation agent guarantees
documentation lags behind code — it becomes someone else's job.

**Decision:** Security is a **gate with a checklist and a named blocking reviewer**, not an owner. Documentation is
part of every agent's Definition of Done for the subsystem it owns. Team-facing narrative docs are owned by the
Product Steward. Seven development agents with disjoint file ownership, not ten with overlapping advice. → **CLAUDE.md §4**

### C10 — Reject: "Alembic, because production repos have migrations" (partially)
**Challenge:** For a 10-hour build with a schema frozen before implementation, a migration *system* earns nothing on
the rubric.

**Decision:** Keep Alembic, but with a hard rule: **exactly one autogenerated baseline revision**, created after the
schema freeze. If the schema must change during the build, we drop and re-baseline rather than accumulate
half-tested migrations. Cost: ~15 minutes. Benefit: the repo is genuinely extensible and does not look like a
throwaway. Any second migration during the hackathon is a signal that we broke the design freeze. → **ADR-011**

### C11 — Correct: the "before/after" numbers must be measured, not invented
**Challenge:** The supplied brief asks for a measurable comparison and offers plausible-looking numbers. Presenting
unmeasured numbers as measurements is the fastest way to lose a judge who asks one follow-up question.

**Decision:** The comparison table ships with **targets**, explicitly labelled as targets, plus a required team
action: run and time the manual baseline once before the demo and replace the estimates with real figures. If we
don't have time to measure, we present the comparison qualitatively. → **`docs/01-PRODUCT-VISION.md` §7**

---

## 4. What survived review unchanged

These parts of the supplied brief were tested and kept:

- **The lifecycle** (goal → context → plan → evidence → approval → execution → memory) is correct and is the
  product. Everything hangs off it.
- **Human-in-the-loop as a first-class object**, not a confirmation dialog.
- **Modular monolith over microservices.** Nothing about this workload justifies network boundaries.
- **No RAG / no vector database.** Memory here is small, structured, and relational. A vector store would add
  infrastructure, latency, and opacity to solve a problem we do not have. Structured memory is also *auditable*,
  which a vector store is not — and auditability is the product.
- **Provider abstraction with automatic key discovery and rotation.** Correct instinct, correctly scoped.
- **Configuration over code.** Adding an API key must never require a code change.
- **SQLite.** Right answer for single-node, read-heavy, low-concurrency workloads. Zero operational cost.

---

## 5. Risks that survive the design

| # | Risk | Impact | Prevention | Recovery |
|---|---|---|---|---|
| R1 | Free-tier quota exhausted mid-demo | Fatal to demo | Key pool + rotation + cooldown; ≤3 model calls per run; pre-warm before demo | Cached "golden run" replay mode, seeded from a recorded run |
| R2 | Model returns unparseable/invalid plan JSON | Run stalls | Structured output schema + strict validation + one bounded retry at a lower temperature | Degrade to a template plan built from retrieval alone; surfaced honestly as "limited plan" |
| R3 | Scope creep into a chat interface | Loses originality points | "Won't build: a chat box" is written into CLAUDE.md as a hard rule | Product Steward has authority to cut, no debate |
| R4 | Frontend polish consumes engine time | Half-working demo | Vertical slices; the Run surface is built before Workspace/Ledger | Ship Run + Ledger only; Workspace home degrades to a goal bar |
| R5 | Grounding gate rejects too much, brief looks empty | Weak demo | Tune thresholds against the seeded workspace during Phase 7 | Show `unverified` claims greyed rather than dropped |
| R6 | Demo laptop offline / network hostile | Fatal | Run backend + frontend locally; no CDN fonts; replay mode | Replay mode requires zero network |
| R7 | Team misdescribes simulated data as live | Credibility loss with judges | Honesty rule in CLAUDE.md; on-screen source badge; rehearsed wording | Correct immediately and openly |

---

## 6. Scope verdict (MoSCoW)

**Must — the demo does not exist without these**
Auth · goal capture · 8-stage run engine · SimulatedConnector (mail, calendar, docs, notes) · the Brief with
grounded footnotes · Action Deck (approve / modify / reject / defer) · execution with undo · outcome view ·
memory + **Standing Decisions** · Ledger · provider layer with key rotation · SSE orchestration stream.

**Should — buy real points if time remains**
Workspace home with an Attention list · ⌘K goal capture · evidence drawer · ledger filtering · re-run.

**Could — only after everything above is polished**
`GoogleConnector` behind env flags · export Brief as PDF · context map visualisation.

**Won't build — explicitly rejected**
A chat interface. Multi-user collaboration. Mobile app. Vector database / RAG. Redis / Celery. WebSockets.
Settings pages. Model or prompt selection exposed to the user. Any screen that exists to show that we did work.

---

## 7. Predicted score and where the risk sits

| Criterion | Weight | Predicted | Reasoning |
|---|---:|---:|---|
| Originality | 30% | 26–28 | Standing Decisions and the Brief-with-footnotes are not variations on a chatbot |
| Product vision | 25% | 22–24 | Thesis is one sentence, and every screen visibly serves it |
| Technical architecture | 20% | 17–19 | Determinism boundary, grounding gate, provider/connector abstraction |
| Practical usefulness | 15% | 11–13 | Capped by the simulated workspace — honest, but not live data |
| Presentation | 10% | 8–9 | Single-surface Run; four-minute scripted story |
| **Total** | | **84–93** | |

**Largest downside risk:** running out of time and shipping a beautiful Brief with a non-functional Execute button.
Mitigation is the build order in `docs/09-BUILD-PLAN.md` — execution and undo are built in the *same* slice as the
Action Deck, never after it.

---

## 8. Go / No-Go

**GO.** The design is frozen as of this document. Changes to frozen contracts (data model, API, runtime stage
sequence) after this point require an ADR and the System Architect's approval, per `CLAUDE.md`.

Implementation may begin only after the user approves this review and the accompanying documents.
