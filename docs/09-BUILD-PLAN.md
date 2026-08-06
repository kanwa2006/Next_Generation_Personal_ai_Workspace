# Build Plan

**Budget:** ~10 hours of implementation, after the design freeze.
**Principle:** every hour must increase demo quality, and every checkpoint must leave the repository runnable.

---

## 1. The build order rule

We build in **vertical slices**. A slice is not "the backend" or "the frontend" — it is a thin, working path from
data to pixel that can be demonstrated.

The single most dangerous failure mode in this project is **shipping a beautiful Brief with a dead Execute button.**
Therefore: **the Action Deck and the Executor are built in the same slice.** Approval without execution is a mockup,
and a mockup loses the technical-architecture score.

---

## 2. Phases

```mermaid
gantt
    title 10-hour build
    dateFormat  HH
    axisFormat  H+%H

    section Foundation
    P1 Scaffold both apps           :p1, 00, 1h
    P2 Backend core + auth          :p2, after p1, 1h
    P3 Provider layer + key pool    :p3, after p1, 1h
    P4 Design system + app shell    :p4, after p1, 1h

    section Engine
    P5 Connector + seeded workspace :p5, after p2, 1h
    P6 Runtime stages 1-4           :p6, after p3, 2h

    section The product
    P7 Run surface + Action Deck + Executor :crit, p7, after p6, 3h
    P8 Memory + Standing Decisions + Ledger :p8, after p7, 1h
    P9 Workspace home                :p9, after p8, 0.5h

    section Close
    P10 Polish + failure states      :p10, after p9, 1h
    P11 Docs + demo rehearsal        :p11, after p10, 1h
```

*(P2/P3/P4 and P5/P6 overlap across owners — see the parallel plan in `CLAUDE.md §8`. Total wall-clock ≈ 10h.)*

---

## 3. Phase detail

### P1 — Scaffold (1h) · everyone
**Goal:** both applications start, and the boundary linter runs.

- `uv` project, FastAPI app factory, `/system/health` returning real DB status
- Vite + React + TS + Tailwind + shadcn/ui init, one route rendering
- `.env.example`, `.gitignore`, `scripts/verify.py` skeleton with rules 1–4
- SQLAlchemy models transcribed from `docs/05` **in full** — the schema is frozen, so transcribe it once, completely
- One Alembic baseline revision generated

**Checkpoint:** `uvicorn` serves `/system/health`; `pnpm dev` renders; `verify.py` exits 0.
**Do not proceed until this is true.**

### P2 — Backend core + auth (1h) · platform-engineer
- `core/config.py` (pydantic-settings), `core/errors.py` taxonomy + handlers, structured logging with `request_id`
- Argon2id hashing, JWT issue/verify, refresh rotation with family revocation
- `/auth/register|login|refresh|logout|me`, `slowapi` limits
- Repository base with mandatory `user_id`

**Checkpoint:** register → login → authenticated `/auth/me` → refresh → logout, all by `curl`.
**Gate S runs here, not later.** Auth is never retrofitted.

### P3 — Provider layer (1h) · runtime-engineer
- `ports/llm.py`, `providers/keypool.py`, `providers/manager.py`, `providers/gemini.py`
- Regex key discovery, round-robin, health states, cooldown, quota classification, auto-recovery
- Model chain from `.env`; startup probe via `client.models.list()`; degrade rather than crash
- `FakeLLMProvider` for tests
- **Tests written here, not later** — rotation, cooldown, quota, fallback, recovery

**Checkpoint:** with two keys, forcing a 429 on key 1 transparently serves the request from key 2.
This is the highest-risk-to-demo subsystem; it is tested at the moment it is written.

### P4 — Design system + shell (1h) · experience-architect → interface-engineer
- `design/tokens.css`, self-hosted fonts, primitives: Button, Card, Drawer, Skeleton, Field, Badge
- App shell, router, error boundary, auth screens, `lib/api.ts`, `lib/auth.ts` (in-memory token + refresh interceptor)
- Types generated from OpenAPI

**Checkpoint:** sign in from the UI and land on an empty Workspace.

### P5 — Connector + seeded workspace (1h) · runtime-engineer
- `ports/connector.py` with the capability manifest
- `SimulatedConnector`: fetch, execute, undo — writes really mutate `source_items`
- ~40 fixture items with dates relative to today
- **The planted connection**: an unfulfilled commitment + an unshared document + a dependent agenda item, reachable
  only through the entity graph
- Entity extraction and edge building on seed

**Checkpoint:** `GET /workspace/summary` returns three real attention items derived from the graph, in < 80 ms.

### P6 — Runtime stages 1–4 (2h) · runtime-engineer
- `RunState`, engine state machine, event bus, SSE endpoint
- INTERPRET (prompt + schema) → RETRIEVE (scoring + graph expansion) → PLAN (prompt + schema) → GROUND (citation
  resolution, confidence, blast radius, standing-decision filter)
- `POST /runs` returning in < 300 ms, streaming thereafter

**Checkpoint:** a goal produces a grounded plan with resolvable citations, visible as raw JSON. Full run completes
offline against `FakeLLMProvider`.

### P7 — The Run surface ⭐ (3h) · interface-engineer + runtime-engineer — **critical path**
This is the product. It gets the largest single block and the best-rested hours.

- `useRunStream` (fetch + ReadableStream SSE parser), Zustand store
- Phase A Orchestrating: narrated lines, live evidence chips, cancel
- Phase B Deciding: **the Brief** with footnotes and hover linking, evidence drawer; **the Action Deck** with blast
  radius, reversibility badge, confidence link, per-card approve/edit/reject/defer
- `POST /decisions` with evidence snapshot; `POST /execute` with the server-side approval guard
- **EXECUTE + VERIFY stages, in this phase** — cards transition in place; undo tokens with countdown
- Phase D Outcome: what-changed block linking to real artifacts

**Checkpoint:** the complete demo runs end-to-end: goal → brief → approve 3, reject 1, edit 1 → execute → undo one.
If this checkpoint slips, cut P8 and P9 before cutting anything here.

### P8 — Memory, Standing Decisions, Ledger (1h) · platform + interface
- LEARN stage: deterministic pattern detection, model-phrased rule, one offer per run maximum
- `/memory` page: rules and learned facts, plain English, instant permanent delete
- `/ledger` page: append-only rows with frozen evidence snapshots

**Checkpoint:** reject the same action kind twice → rule offered → accepted → visible in `/memory` → the next run
visibly suppresses the matching action and says so.
**This checkpoint is the originality score.** Rehearse it specifically.

### P9 — Workspace home (0.5h) · interface-engineer
- Attention list, goal bar with ⌘K, in-flight and recent sections, the three empty states

### P10 — Polish and failure states (1h) · everyone
- Every empty, loading, and error state from `docs/02 §6`
- Motion pass; `prefers-reduced-motion`; focus rings; contrast verification
- Keyboard path for the entire demo
- Forced-failure walkthrough: kill the provider, kill a connector, force invalid plan JSON — confirm each degrades
  as specified

### P11 — Docs and rehearsal (1h) · product-steward + assurance-engineer
- README, final verification report, presentation notes
- **Three full demo run-throughs with no saves.** Time each one.
- Record the golden-run replay fixture as offline insurance
- Measure the manual baseline and replace the estimated numbers in `docs/01 §7`

---

## 4. Checkpoint gate

At every checkpoint, all five must hold:

1. Backend starts · 2. Frontend builds · 3. `verify.py` passes · 4. Tests pass · 5. The demo path still works.

If any fails, **fix it before starting the next phase.** A broken checkpoint compounds; it never resolves itself.

---

## 5. Cut order

When time runs short, cut in exactly this order. The Product Steward decides; the decision is not debated.

| Order | Cut | Cost of cutting |
|---:|---|---|
| 1 | Ledger filtering | None visible |
| 2 | Context map visualisation | None — it was a Could |
| 3 | Workspace home → goal bar only | Small: less orientation, demo still works |
| 4 | Re-run from a previous run | None for the demo |
| 5 | Ledger page → surface history inside Memory | Moderate: weakens the accountability story |
| 6 | VERIFY stage → assume success | Moderate: weakens trust |

**Never cut, at any cost:** the approval guard · undo · the grounding gate · Standing Decisions · key rotation ·
failure states. Each of these *is* a rubric line item.

---

## 6. Time-boxing

| Activity | Box | On expiry |
|---|---|---|
| Any single bug | 25 min | Stop. Note it. Route around it. Return only if it blocks the demo. |
| Prompt tuning | 20 min per stage | Accept the current output and move on |
| Visual polish on one component | 15 min | Ship it and move on |
| Debating an approach | 5 min | The owning agent decides; record it as an ADR later |

---

## 7. What "done" looks like at hour 10

- Sign in → Workspace with real attention items
- One goal → narrated orchestration → grounded Brief with working footnotes
- Five actions with blast radius, reversibility, and explainable confidence
- Approve some, reject one, edit one → real execution → real undo
- A Standing Decision offered, accepted, and visibly constraining the next run
- A Ledger that can answer "why did this happen?"
- Provider key rotation working under a forced failure
- Every failure path degrading gracefully
- Documentation complete and consistent
- The demo performed three times without a save
