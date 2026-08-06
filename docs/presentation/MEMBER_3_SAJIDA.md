# Presentation Script — Sajida Khatun

**Role:** Backend & Platform Engineer
**Segment:** Runtime Lifecycle → FastAPI → Provider Layer & Key Rotation → Security → Database → Authentication
**Target time:** ~90 seconds
**You speak while the app is genuinely working on screen — the orchestration narration and evidence chips appearing live is your best visual aid. Use it; don't talk over it, talk *with* it.**

---

## Before you speak

**Screen to display:** The Run page, mid-orchestration — the narrated progress lines ("Reading your goal", "Gathering context from your workspace", "Building a plan", "Checking every claim against its source") and evidence chips fading in one by one.

**Body language:** Point at the screen as each line completes, in sync with your words. This segment lands or falls on timing — if the app finishes before you're done talking, that's fine, keep talking over the finished Brief; if it's still running when you finish, hand off anyway (Bhavesh's segment can absorb a few extra seconds naturally).

---

## Speaking script

*(Point at the first narration line as it appears or has just completed.)*

> "What Sree Hasini just triggered isn't a single AI call — it's a pipeline. Eight stages, always in the same order: Interpret, Retrieve, Plan, Ground, Approve, Execute, Verify, Learn. And here's the part I actually care about as a backend engineer: only three of those eight — Interpret, Plan, and Learn — ever talk to a model. The other five are ordinary, deterministic Python code that we can unit test with zero network calls."

*(Point at "Reading your goal" completing.)*

> "Right now it just finished Interpret — turning that goal sentence into a structured objective. Next — 'Gathering context' — that's Retrieve, and it's **not** an AI call at all. It's a scoring function walking an entity graph across everything in the connected workspace, ranking by relevance, recency, and who's involved. That's how it can reach a document that shares zero keywords with your goal, just because it's connected to the same project and the same person."

*(If evidence chips are visible, gesture at them.)*

> "Each of those chips is a real piece of context it found and is about to reason over."

*(Transition to backend infrastructure — plain English first.)*

> "Behind all of this is a FastAPI backend — Python, fully async — talking to a SQLite database through SQLAlchemy. Every single database query in this codebase is required to filter by the logged-in user's ID at the repository layer. Not in the route, not as an afterthought — enforced structurally, so there is no code path that can accidentally leak one user's data to another."

*(Now the provider layer — this is your strongest, most concrete technical point. Slow down here.)*

> "One thing I'm genuinely proud of: API key management. This app auto-discovers every Gemini API key in the environment — you can drop in `GEMINI_API_KEY_1`, `_2`, `_3`, as many as you want, and it finds all of them automatically, no code change, no restart-and-reconfigure. Then it round-robins across them. If one key hits a quota limit or a transient failure, the pool marks it cooling, backs off exponentially, and keeps serving requests from the next healthy key — completely invisibly to the user. We validated this live, with real Gemini keys and real quota limits, not just in tests."

*(Security — quick, confident, specific.)*

> "On authentication: passwords are hashed with Argon2id, never stored in plain text. The access token lives only in browser memory — never in local storage, so it can't be stolen by a script injection. The refresh token is an HttpOnly cookie that rotates on every use, and if a stolen token is ever replayed, we detect it and revoke the entire session family immediately."

*(Transition — hand off, look toward Bhavesh.)*

> "So that's the plan Praxis just built — and built honestly. Now the moment that matters most: what happens when a human has to decide. Bhavesh."

---

## Runtime explanation (for your own understanding, and for deeper Q&A)

The eight stages, exactly as implemented in `backend/app/runtime/`:

| Stage | Type | What it actually does |
|---|---|---|
| **Interpret** | 🧠 model call | Goal text → structured objective (intent, entities, deliverables, ambiguities). Falls back to keyword extraction, honestly labeled, if the model is unreachable. |
| **Retrieve** | ⚙ deterministic | Ranks connected workspace items by a weighted formula (entity overlap, recency, keyword match, participant overlap, thread continuity); expands two hops across the entity graph. |
| **Plan** | 🧠 model call | Produces claims (with citations) and proposed actions, constrained to the connector's actual supported action kinds. |
| **Ground** | ⚙ deterministic | Resolves every citation against what was actually retrieved; unresolvable ones are marked `unverified`, never silently dropped. Computes reversibility, blast radius, and a *computed* (not model-reported) confidence score. |
| **Approve** | 👤 human | Nothing proceeds without a stored decision record. |
| **Execute** | ⚙ deterministic | Performs only approved actions. Makes zero model calls — it cannot improvise. |
| **Verify** | ⚙ deterministic | Confirms the execution's own reported outcome. |
| **Learn** | 🧠 model call, human-confirmed | Detects a repeated rejection pattern deterministically; a model only phrases the offer sentence. |

## Architecture explanation, in your own words if asked to go deeper

- **Modular monolith**, not microservices — one process, module boundaries enforced by an import linter (`scripts/verify.py`), not by network calls.
- **Provider abstraction**: business logic never talks to Gemini directly. There's exactly one file in the whole repository allowed to import the Gemini SDK — everything else goes through a generic interface, so swapping providers later is a config change, not a rewrite.
- **Connector abstraction**: the workspace data source is the same kind of interface — the demo runs against a seeded, deterministic simulated workspace so the presentation never depends on live Gmail/Calendar OAuth, but the interface is real and a live Google connector would plug in without touching the runtime.

---

## Possible judge questions

**Q: "What happens if all your API keys hit quota during this demo?"**
> A: "The pool would show a degraded state, and the pipeline falls back gracefully — Interpret uses keyword extraction, Plan returns a context-only brief with no actions, and it says so honestly on screen rather than crashing or hallucinating. We tested this exact path deliberately."

**Q: "Why SQLite instead of Postgres?"**
> A: "Single-node, single-writer workload, zero setup — exactly right for this scope. The repository layer means swapping the database later is a connection-string change, not an application rewrite."

**Q: "How do you prevent one user from seeing another user's data?"**
> A: "Every repository method requires a user ID and filters by it — there's no method that fetches a row by ID alone. And cross-user access returns 404, not 403, so it doesn't even confirm the other user's data exists."

**Q: "Is the key rotation actually tested, or just designed?"**
> A: "Both — it has a dedicated automated test suite, and we validated it live against the real Gemini API during final testing, including a genuine bug we caught and fixed: our first version blocked the entire server for several seconds per request because a synchronous API call wasn't properly async. That's fixed and retested."

**Q: "Why only three model calls instead of using AI for everything?"**
> A: "Cost, latency, and trust. Two to three calls per goal instead of ten or more means it's fast and cheap enough to survive a room full of judges hitting free-tier quota. And more importantly — every other stage is deterministic, so we can *prove* what it does instead of just hoping."

---

## What to avoid saying

- Don't read code line-by-line. Describe behavior, point at the screen.
- Don't claim 100% uptime or perfection — say what's tested and how, and if asked about a limitation, name it honestly (see `JUDGE_QA.md`).
- Don't let this segment run long because the pipeline is still processing — if it finishes early, that's fine, keep going; if it's slow, keep talking calmly, never apologize for the network.
