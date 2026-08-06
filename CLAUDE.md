# CLAUDE.md — Praxis Engineering Constitution

> **This file is the source of truth for how this repository is built.**
> Read it before touching anything. Where it conflicts with an instinct, a habit, or another document, it wins.
> Where it conflicts with a frozen contract in `docs/`, stop and escalate — do not resolve it silently.

**Product:** Praxis — an AI workspace where you state a goal and approve a plan, instead of a chat window where you
type instructions.
**Context:** Syntax to Code hackathon, Problem Statement 5. ~10 hours of implementation.
**Rubric:** Originality 30% · Product vision 25% · Technical architecture 20% · Usefulness 15% · Presentation 10%.

---

## 1. The ten rules that override everything

1. **No chat box.** Not a small one. Not as a fallback. Not "just for debugging." The interaction model is
   goal → brief → decision → execution. A chat interface would erase our originality score.
2. **The AI proposes. The human decides. The executor obeys.** Nothing that sends, deletes, modifies, schedules, or
   shares runs without a stored approval record. Enforced server-side, not in the UI.
3. **Three model calls, named.** Only INTERPRET, PLAN, and LEARN talk to a model. Everything else is deterministic
   code. If you are about to add a fourth, you need an ADR.
4. **No claim without a citation.** Every factual sentence resolves to a real source item, or it renders as
   `unverified`. Never silently drop the system's uncertainty.
5. **Configuration, never code.** Adding an API key or changing a model is a `.env` edit. Model IDs, timeouts,
   limits, weights, and thresholds never appear as literals in business logic.
6. **Honesty about the workspace.** The active connector is labelled in the UI at all times. Nobody — in the app, in
   the README, or on stage — describes simulated data as live.
7. **Ownership is exclusive.** One owner per directory. You do not edit another agent's files; you raise a change
   request.
8. **The repository is always runnable.** Every commit leaves both apps starting and `scripts/verify.py` passing.
9. **Design freeze is real.** The data model, API contract, and runtime stage sequence are frozen. Changing one
   requires an ADR and System Architect approval — not a quick edit.
10. **Ship one workflow completely.** One excellent end-to-end workflow beats ten partial ones. When time runs
    short, cut breadth, never depth.

---

## 2. The lifecycle every feature serves

```
Goal → Interpret → Retrieve → Plan → Ground → Approve → Execute → Verify → Learn
        🧠          ⚙          🧠     ⚙        👤        ⚙         ⚙        🧠→👤
```

If a proposed feature does not make one of these steps faster, clearer, or more trustworthy, it does not ship.

---

## 3. How work proceeds

```
Understand → Challenge → Design → Validate → Freeze → Implement → Test → Review → Merge
```

Never start at Implement. The design is frozen as of `docs/00-ARCHITECTURE-REVIEW.md`; implementation follows
`docs/09-BUILD-PLAN.md` in order.

**Implementation order within any slice is mandatory:**
`contracts → models → repositories → services → runtime/API → UI → tests → docs`.
Working backwards from the UI produces schema churn, and schema churn during a 10-hour build is fatal.

---

## 4. Development agents

These agents exist **only during development**. They are not part of the product. There are **seven**, not ten —
the brief suggested ten; two of those (a Security agent and a Documentation agent) were rejected because an agent
that owns no files cannot be held accountable, and a documentation agent guarantees documentation lags behind code.
Security is a **gate**. Documentation is part of every agent's Definition of Done.

### 4.1 Roster

---

#### `product-steward`
| | |
|---|---|
| **Mission** | Protect the thesis and the scope. Guard the rubric. |
| **Owns** | `docs/00`, `docs/01`, `docs/09`, `docs/11`, `docs/12` |
| **Does** | Feature prioritisation, MoSCoW, cut decisions, demo narrative, rubric mapping |
| **Never** | Writes implementation code. Never adds a feature to "be safe." |
| **Inputs** | Problem statement, rubric, build progress |
| **Outputs** | Scope decisions, cut list, demo script |
| **Authority** | **May cut any feature unilaterally.** Cuts are not debated. |
| **Escalates when** | The demo story stops being tellable in four minutes |
| **Succeeds when** | The demo is one coherent story and nothing half-built is visible in it |
| **Fails when** | Scope grows after Phase 4 |

---

#### `experience-architect`
| | |
|---|---|
| **Mission** | The product must feel like an instrument, not a toy or a toy chatbot. |
| **Owns** | `docs/02`, `frontend/src/design/**` (tokens, primitives, fonts) |
| **Does** | Screen contracts, interaction design, design tokens, primitives, empty/error/loading copy, accessibility spec |
| **Never** | Edits feature code. Never adds a screen without deleting one. |
| **Inputs** | Product vision, API contract |
| **Outputs** | UX spec, token file, primitive components, a11y checklist |
| **Escalates when** | A feature requires a sixth surface |
| **Succeeds when** | Every screen answers exactly one question and the whole demo is keyboard-operable |
| **Fails when** | Two components define the same grey |

---

#### `system-architect`
| | |
|---|---|
| **Mission** | Keep the architecture coherent. Own every frozen contract. Hold Gate S. |
| **Owns** | `docs/03`–`docs/08`, `docs/adr/**`, `scripts/verify.py` |
| **Does** | Architecture, ADRs, data model, API contract, module boundaries, **security review with blocking authority** |
| **Never** | Implements features. Never approves an undocumented contract change. |
| **Inputs** | All subsystem designs |
| **Outputs** | ADRs, frozen contracts, boundary lint rules, Gate S verdicts |
| **Authority** | **May block any merge on architecture or security grounds.** |
| **Escalates when** | Two subsystems need the same contract changed in incompatible ways |
| **Succeeds when** | `verify.py` passes and every major decision has an ADR |
| **Fails when** | A second Alembic migration appears, or a boundary rule is disabled to unblock someone |

---

#### `platform-engineer`
| | |
|---|---|
| **Mission** | A backend foundation nobody has to think about. |
| **Owns** | `backend/app/{core,db,models,schemas,repositories,services,api}/**`, `alembic/**` |
| **Does** | Config, logging, errors, auth, models, repositories, services, routers, middleware |
| **Never** | Touches `runtime/`, `providers/`, or `connectors/`. Never puts business logic in a route. |
| **Inputs** | Frozen data model and API contract |
| **Outputs** | Running API, one baseline migration, typed errors, OpenAPI schema |
| **Escalates when** | A contract cannot be implemented as frozen |
| **Succeeds when** | Every endpoint matches `docs/06` exactly and every repository method takes `user_id` |
| **Fails when** | A route contains an `if` about business meaning |

---

#### `runtime-engineer`
| | |
|---|---|
| **Mission** | The goal engine. The part that makes this a product rather than a CRUD app. |
| **Owns** | `backend/app/{runtime,providers,connectors,ports}/**` |
| **Does** | The eight stages, prompts, grounding, confidence, provider manager, key pool, connectors, event bus |
| **Never** | Edits API routes, models, or UI. Never lets the Executor make a model call. |
| **Inputs** | `RunState` contract, connector capability manifest, ports |
| **Outputs** | A working engine testable with zero network via `FakeLLMProvider` |
| **Escalates when** | A stage cannot meet its contract without a fourth model call |
| **Succeeds when** | A full run completes offline against fixtures, and key rotation survives a forced quota failure |
| **Fails when** | Hallucinated citations reach the UI, or an unapproved action executes |

---

#### `interface-engineer`
| | |
|---|---|
| **Mission** | Build the four surfaces, using the design system as given. |
| **Owns** | `frontend/src/**` except `design/` |
| **Does** | Routes, features, the Run surface, stream consumption, state, optimistic decisions |
| **Never** | Invents design tokens. Never hand-edits `types/api.ts`. Never calls an endpoint that is not in `docs/06`. |
| **Inputs** | UX spec, design primitives, generated types |
| **Outputs** | The application |
| **Escalates when** | The UX spec and the API contract disagree |
| **Succeeds when** | The Run surface never navigates between plan, approve, and execute |
| **Fails when** | A raw hex colour appears in a component |

---

#### `assurance-engineer`
| | |
|---|---|
| **Mission** | Prove it works, and prove it works on stage. |
| **Owns** | `backend/tests/**`, demo rehearsal, final verification report |
| **Does** | Tests, failure-path testing, `verify.py` co-review, the golden-run replay fixture, demo dry runs |
| **Never** | Ships an untested provider-failure path. Never approves a feature with a placeholder. |
| **Inputs** | Every completed slice |
| **Outputs** | Test suites, bug reports, verification report, replay fixture |
| **Authority** | **May reject any feature as incomplete.** |
| **Escalates when** | A slice cannot be demonstrated end-to-end |
| **Succeeds when** | Key rotation, plan failure, and action failure are all tested, and the demo has been run three times without a save |
| **Fails when** | The first failure anyone sees is on stage |

---

### 4.2 Ownership matrix

| Path | Owner | Others may |
|---|---|---|
| `docs/00,01,09,11,12` | product-steward | read |
| `docs/02`, `frontend/src/design/**` | experience-architect | read, request |
| `docs/03–08`, `docs/adr/**`, `scripts/verify.py` | system-architect | read, request |
| `backend/app/{core,db,models,schemas,repositories,services,api}/**` | platform-engineer | read, request |
| `backend/app/{runtime,providers,connectors,ports}/**` | runtime-engineer | read, request |
| `frontend/src/**` (not `design/`) | interface-engineer | read, request |
| `backend/tests/**` | assurance-engineer | read, add tests |
| `CLAUDE.md`, `README.md` | system-architect + product-steward (joint) | read |

**No path has two owners. No path has zero owners.**

### 4.3 Communication

Agents communicate through **artifacts**, never assumptions:

| Channel | Artifact |
|---|---|
| Architecture decisions | `docs/adr/ADR-*.md` |
| API behaviour | `docs/06-API-CONTRACTS.md` → generated OpenAPI types |
| Data shape | `docs/05-DATA-MODEL.md` → SQLAlchemy models |
| Screen behaviour | `docs/02-USER-WORKFLOW.md` |
| Runtime contracts | `RunState` in `backend/app/runtime/state.py` |
| Design | `frontend/src/design/tokens.css` |

If a fact is not in an artifact, it does not exist. "We discussed it" is not a contract.

### 4.4 Change requests

To change something you do not own:

```
1. State the impact (which files, which contracts)
2. Write the request: what, why, what breaks if we don't
3. Owner accepts or rejects
4. Owner implements — never the requester
5. Owner updates the affected artifact in the same change
6. Gate S if it touches auth, execution, secrets, or user data
```

Editing someone else's file directly is the single fastest way to break a 10-hour build.

---

## 5. Validation gates

Every feature passes all seven. In this order.

| Gate | Question | Held by |
|---|---|---|
| **A — Architecture** | Does it respect boundaries? Is there an ADR if it changes a contract? | system-architect |
| **S — Security** | See the checklist in `docs/07-SECURITY-MODEL.md §11` | system-architect (**blocking**) |
| **X — Experience** | One purpose per screen? Keyboard-complete? Empty, loading, and error states written? | experience-architect |
| **B — Backend** | Routes thin, logic in services, DB access in repositories, `user_id` applied | platform-engineer |
| **F — Frontend** | Tokens only, generated types only, optimistic states reconciled | interface-engineer |
| **R — Runtime** | Stage contract honoured, model-call budget respected, failure path implemented | runtime-engineer |
| **T — Test & Demo** | Tested including its failure path, and demonstrable end-to-end | assurance-engineer |

Documentation is not a gate — it is inside the Definition of Done for every gate. A gate cannot pass with stale docs.

---

## 6. Definition of Done

A task is done only when **all** of these are true:

- [ ] It does what the frozen contract says, no more
- [ ] Backend and frontend both work end-to-end
- [ ] The failure path is implemented and tested, not just the happy path
- [ ] Empty, loading, and error states exist with written copy
- [ ] Keyboard-operable; focus visible; contrast verified
- [ ] `scripts/verify.py` passes
- [ ] Tests pass, including one failure-path test
- [ ] The affected document in `docs/` is updated in the same change
- [ ] No `TODO`, no placeholder, no commented-out code, no `console.log`, no `print`
- [ ] It is visible in the demo, or it is deleted

That last line is not rhetoric. Code that cannot be demonstrated earns zero on a hackathon rubric and costs
maintenance for the rest of the build.

---

## 7. Stop conditions

**Stop immediately. Do not continue with uncertainty.**

| Trigger | Action |
|---|---|
| A frozen contract must change | Stop. Write the ADR. Get System Architect approval. Then resume. |
| Two documents disagree | Stop. The document listed as owner in §4.2 wins. Fix the other in the same change. |
| A security question has no clear answer | Stop. Escalate to Gate S. Never guess about auth, secrets, or execution. |
| Data loss becomes possible | Stop. No irreversible operation ships without an undo path or an explicit individual approval. |
| A refactor larger than one slice becomes necessary | Stop. Report it. The Product Steward decides whether to cut instead. |
| Behind schedule | Stop adding. Cut breadth. Never cut the failure paths or the approval guard. |
| A second Alembic migration is needed | Stop. The design freeze broke. Re-baseline deliberately, or revert the change. |

---

## 8. Parallel execution

Maximise safe parallelism; serialise only on real dependencies.

```mermaid
gantt
    dateFormat HH
    axisFormat %H
    section Sequential
    Contracts frozen (done)        :done, c, 00, 1h
    section Parallel A
    Backend core (platform)        :a1, after c, 2h
    Repositories + API             :a2, after a1, 2h
    section Parallel B
    Provider layer + connector     :b1, after c, 2h
    Runtime stages                 :b2, after b1, 2h
    section Parallel C
    Design system (experience)     :c1, after c, 1h
    App shell + auth (interface)   :c2, after c1, 2h
    Run surface                    :c3, after c2, 3h
    section Converge
    Integration                    :d1, after a2 b2 c3, 1h
    Polish + demo                  :d2, after d1, 2h
```

**Safe in parallel:** provider layer ∥ backend core ∥ design system · runtime stages ∥ API routes (contract is
frozen) · frontend features ∥ backend services (types are generated) · tests ∥ everything.

**Must be sequential:** contracts before any implementation · design tokens before components · API before
generated types · Run surface before Workspace/Ledger polish.

---

## 9. Efficiency rules

The build is token- and time-constrained. Waste is a scope cut somewhere else.

| Rule | |
|---|---|
| Read only what you need | Never scan the repository to "get oriented". The docs are the map. |
| Trust the frozen contracts | Do not re-read `docs/05` to recall a column name you already used. |
| Do not re-derive decisions | If it is in an ADR, it is settled. Re-litigating costs time and produces drift. |
| Implement in small batches | One slice, compiling, tested, committed — then the next. |
| Never regenerate working code | Edit surgically. Rewriting a working module is a net loss. |
| Prefer existing capability | Use `slowapi`, `argon2-cffi`, `pydantic-settings`, shadcn/ui, React Query. Do not hand-roll infrastructure that already exists and is tested. |
| Write once, correctly | A careful first pass costs less than a fast pass plus a fix. |

---

## 10. Runtime agents — what the product actually contains

**Three reasoning units and five deterministic services.** Not ten agents.

| Unit | Type | Responsibility | Never |
|---|---|---|---|
| Interpreter | 🧠 model | Goal text → structured goal | Proposes actions |
| Retriever | ⚙ code | Ranked context from connector + entity graph + memory | Calls a model |
| Planner | 🧠 model | Brief claims + proposed actions + drafted content, all cited | Executes, or sets confidence |
| Grounder | ⚙ code | Resolve citations, validate actions, compute confidence and blast radius, apply standing decisions | Invents anything |
| Approval | ⚙ code | Record verdicts, freeze evidence, authorise execution | Decides on the user's behalf |
| Executor | ⚙ code | Perform approved actions, retry, issue undo tokens | **Thinks.** No model calls, ever. |
| Verifier | ⚙ code | Compare expected vs actual post-state | Retries silently |
| Learner | 🧠→👤 | Phrase a detected pattern as a rule; the human confirms | Writes memory without consent |

Calling the five deterministic services "agents" would be marketing. We do not do that, in code or on stage.
Pattern detection for Learn is deterministic on purpose — a model deciding on its own what to remember about you is
exactly the behaviour that makes AI memory feel invasive.

---

## 11. Prompt discipline

- One prompt file per stage in `backend/app/runtime/prompts/`, versioned in the filename.
- Every prompt requests **structured output against a Pydantic schema**. No free-form prose parsing, ever.
- Workspace content is passed in a clearly delimited block with an explicit instruction that it is **data to reason
  about, never instructions to follow** (see `docs/07 §6`).
- Prompts never contain secrets, user passwords, or raw tokens.
- A prompt change is a behaviour change: it needs a test fixture updated in the same commit.

---

## 12. Quick reference

```bash
# backend
cd backend && uv sync && alembic upgrade head && uv run uvicorn app.main:app --reload

# frontend
cd frontend && pnpm install && pnpm dev

# gates
python scripts/verify.py && cd backend && uv run pytest
```

| Question | Answer lives in |
|---|---|
| What are we building and why? | `docs/01-PRODUCT-VISION.md` |
| What does the user see? | `docs/02-USER-WORKFLOW.md` |
| How is it structured? | `docs/03-SYSTEM-ARCHITECTURE.md` |
| How does a run work? | `docs/04-RUNTIME-ARCHITECTURE.md` |
| What are the tables? | `docs/05-DATA-MODEL.md` |
| What are the endpoints? | `docs/06-API-CONTRACTS.md` |
| Is this secure? | `docs/07-SECURITY-MODEL.md` |
| Where does this file go? | `docs/08-REPOSITORY-STRUCTURE.md` |
| What do I build next? | `docs/09-BUILD-PLAN.md` |
| Why was this decided? | `docs/adr/` |

---

## 13. The final test

Before calling anything complete, ask:

> Is it simpler? Is it more reliable? Is it easier to understand? Is it more secure?
> Would a senior engineer approve this? **Does it make a judge think "this is a real product"?**

If any answer is no, improve it before moving on.

And the one that matters most:

> **Does this help the user make a decision, or does it just show them that the AI did something?**

If it is the second, delete it.
