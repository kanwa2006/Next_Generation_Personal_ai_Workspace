# System Architecture

**Status:** Frozen. Changes require an ADR and System Architect approval.

---

## 1. Shape of the system

A **modular monolith**. One FastAPI process, one React app, one SQLite file.

Nothing in this workload justifies a network boundary: single user per session, sub-second internal calls, no
independent scaling axis, no independent deploy cadence. Microservices here would buy distributed failure modes and
sell nothing. Modularity is enforced by **module boundaries and interfaces**, not by HTTP between our own code.

```mermaid
graph TB
    subgraph Browser
        UI["React 19 · TypeScript · Vite<br/>Tailwind · shadcn/ui · Framer Motion"]
    end

    subgraph "FastAPI process"
        API["API layer<br/><i>routing, auth, validation, errors</i>"]
        RT["Runtime<br/><i>the goal engine</i>"]
        SVC["Services<br/><i>business logic</i>"]
        REPO["Repositories<br/><i>all DB access</i>"]

        subgraph "Ports (interfaces)"
            LLMP["LLMProvider"]
            CONN["WorkspaceConnector"]
        end

        subgraph Adapters
            GEM["GeminiProvider<br/>+ KeyPool + ModelChain"]
            SIM["SimulatedConnector<br/><i>seeded, read+write+undo</i>"]
            GOO["GoogleConnector<br/><i>designed, env-gated, post-MVP</i>"]
        end
    end

    DB[("SQLite<br/>praxis.db")]
    GAPI["Gemini API"]

    UI -->|"REST + SSE over fetch"| API
    API --> RT
    API --> SVC
    RT --> SVC
    SVC --> REPO
    REPO --> DB
    RT --> LLMP
    RT --> CONN
    LLMP --> GEM --> GAPI
    CONN --> SIM
    CONN -.-> GOO

    style RT fill:#1a1a2e,stroke:#6b7cff,color:#fff
    style LLMP fill:#2a2a1a,stroke:#c9a227,color:#fff
    style CONN fill:#2a2a1a,stroke:#c9a227,color:#fff
```

**The two gold boxes are the whole extensibility story.** Business logic depends on those interfaces and never on
Gemini or on a specific data source. Swapping either is a config change plus one new file.

---

## 2. Dependency rule

Dependencies point **inward, one direction only**:

```
api  →  runtime  →  services  →  repositories  →  models
                ↘  ports (LLMProvider, WorkspaceConnector)
```

| Rule | Enforcement |
|---|---|
| Routes contain no business logic — they parse, authorise, delegate, serialise | Code review; any route body over ~15 lines is a finding |
| Only repositories import SQLAlchemy sessions | Import-lint check in `scripts/verify.py` |
| Runtime never imports adapters, only ports | Same check |
| Services never import `fastapi` | Same check |
| No circular imports | `scripts/verify.py` fails the build |

This is checked mechanically, not by good intentions.

---

## 3. Backend module map

```
backend/app/
├── main.py                   # app factory, lifespan, router mount
├── core/
│   ├── config.py             # Settings (pydantic-settings) — the ONLY reader of os.environ
│   ├── security.py           # argon2 hashing, JWT encode/decode
│   ├── errors.py             # error taxonomy + handlers
│   ├── logging.py            # structured JSON logs, request_id binding
│   └── deps.py               # FastAPI dependencies (current_user, db, engine)
├── db/
│   ├── session.py            # engine, session factory, PRAGMA setup
│   └── base.py               # declarative base
├── models/                   # SQLAlchemy ORM — one file per aggregate
├── schemas/                  # Pydantic request/response — never reused as ORM
├── repositories/             # ALL database access lives here
├── services/
│   ├── auth_service.py
│   ├── workspace_service.py  # attention rules, summary
│   ├── memory_service.py     # memory + standing decisions
│   └── ledger_service.py
├── runtime/                  # ← the goal engine (docs/04)
│   ├── engine.py             # the state machine
│   ├── state.py              # RunState — the shared object
│   ├── stages/               # interpret · retrieve · plan · ground · execute · verify · learn
│   ├── prompts/              # versioned prompt templates, one file each
│   └── events.py             # SSE event bus
├── ports/
│   ├── llm.py                # LLMProvider protocol + Completion types
│   └── connector.py          # WorkspaceConnector protocol + Action/Capability types
├── providers/
│   ├── manager.py            # model chain, retries, fallback, probe
│   ├── keypool.py            # discovery, rotation, health, cooldown
│   └── gemini.py             # THE ONLY file that imports google-genai
├── connectors/
│   ├── simulated/            # seeded world + fixtures
│   └── google/               # env-gated, post-MVP
└── api/v1/                   # routers: auth, workspace, runs, memory, ledger, system
```

**One responsibility per file. One owner per directory** (see `CLAUDE.md §4`).

---

## 4. Frontend module map

```
frontend/src/
├── app/                      # router, providers, error boundary
├── design/                   # ⚠ owned by Experience Architect
│   ├── tokens.css            # the single source of colour/space/type
│   └── primitives/           # Button, Card, Drawer, Skeleton, Field…
├── features/
│   ├── auth/
│   ├── workspace/            # attention list, goal bar
│   ├── run/                  # ⭐ the Run surface
│   │   ├── phases/           # Orchestrating · Deciding · Executing · Outcome · Learning
│   │   ├── Brief/            # narrative + footnotes + evidence drawer
│   │   ├── ActionDeck/       # cards, decisions, blast radius, undo
│   │   └── useRunStream.ts   # fetch+ReadableStream SSE consumer
│   ├── ledger/
│   └── memory/
├── lib/
│   ├── api.ts                # typed client; the only place fetch is called
│   ├── auth.ts               # in-memory access token + refresh interceptor
│   └── sse.ts                # SSE frame parser
├── stores/
│   └── runStream.ts          # Zustand — live run state only
└── types/                    # generated from backend OpenAPI
```

**State ownership, stated once:**

| Kind of state | Owner | Why |
|---|---|---|
| Server data (runs, ledger, memory, workspace) | **React Query** | Caching, revalidation, retries are solved |
| Live run stream | **Zustand** (one small store) | High-frequency events must not thrash the query cache |
| Form/local UI | `useState` | No ceremony for local concerns |
| Auth access token | Module-scoped variable in `lib/auth.ts` | Never in `localStorage`, never in a store that could be serialised |

No Redux. No context-provider pyramids. Types are **generated** from the backend's OpenAPI schema, so the frontend
cannot drift from the contract.

---

## 5. Request lifecycle

```mermaid
sequenceDiagram
    participant C as Client
    participant M as Middleware
    participant R as Route
    participant S as Service
    participant P as Repository
    participant D as SQLite

    C->>M: HTTP request
    M->>M: request_id · structured log · CORS · security headers · rate limit
    M->>R: dispatch
    R->>R: Pydantic validation
    R->>R: resolve current_user from Bearer token
    R->>S: delegate (no logic in the route)
    S->>P: repository call
    P->>D: SQLAlchemy, inside a transaction
    D-->>P: rows
    P-->>S: domain objects
    S-->>R: result
    R-->>C: Pydantic response model
    Note over M,C: any raised AppError → typed JSON<br/>{error:{code,message,request_id}}<br/>never a stack trace
```

---

## 6. Provider architecture

The single most-specified requirement in the brief: **adding an API key must never require a code change.**

```mermaid
graph LR
    RT["Runtime stage"] -->|"complete(messages, schema, tier)"| PM["ProviderManager"]
    PM --> MC["Model chain<br/><i>from .env</i>"]
    PM --> KP["KeyPool"]
    KP --> K1["key #1 · healthy"]
    KP --> K2["key #2 · cooling 43s"]
    KP --> K3["key #3 · healthy"]
    PM --> GP["GeminiProvider<br/><i>only SDK importer</i>"]
    GP --> API["Gemini API"]

    style PM fill:#1a1a2e,stroke:#6b7cff,color:#fff
    style KP fill:#2a2a1a,stroke:#c9a227,color:#fff
```

### Key discovery
At startup, `KeyPool` scans the environment with a regex derived from registered provider prefixes:

```
^(?P<provider>[A-Z0-9]+)_API_KEY(_(?P<index>\d+))?$
```

`GEMINI_API_KEY`, `GEMINI_API_KEY_1` … `GEMINI_API_KEY_47` are all discovered. **No count is configured anywhere.**
Adding a key is one line in `.env` and a restart.

### Key health

```mermaid
stateDiagram-v2
    [*] --> Healthy
    Healthy --> Cooling: 429 / quota exceeded
    Healthy --> Degraded: transient 5xx or timeout
    Degraded --> Healthy: next success
    Degraded --> Cooling: 3 consecutive failures
    Cooling --> Healthy: cooldown elapsed (exponential, capped)
    Healthy --> Disabled: 401 / 403 — key is invalid
    Disabled --> [*]: requires operator action
```

Selection is round-robin over healthy keys. A request that fails on a transient or quota error is retried on the
**next** key immediately — the user never sees a rotation event. Invalid keys are disabled permanently and logged
loudly at startup, because a typo in `.env` should be obvious, not silent.

### Model chain and the startup probe
Model IDs live **only** in `.env`:

```
PRAXIS_MODEL_FAST=gemini-2.5-flash-lite,gemini-2.5-flash
PRAXIS_MODEL_BALANCED=gemini-2.5-flash,gemini-2.5-flash-lite
```

On startup the manager calls `client.models.list()` and intersects the configured chains with what is actually
reachable and supports generation. Unreachable models are dropped from the chain with a warning; the app starts
anyway. **We never assume a model exists — we ask.** This was written after verifying that Google's own
documentation currently disagrees with itself about live model IDs and the SDK call surface.

Fallback order on failure: next key → next key → next model in the tier → next tier → typed `ProviderError`.

---

## 7. Connector architecture

```python
class WorkspaceConnector(Protocol):
    def capabilities(self) -> ConnectorCapabilities: ...
    def fetch(self, since: datetime, kinds: list[ItemKind]) -> list[SourceItem]: ...
    def execute(self, action: Action) -> ExecutionResult: ...   # returns undo_token if reversible
    def undo(self, undo_token: str) -> None: ...
```

`ConnectorCapabilities` declares, **per action kind**, whether it is supported and its reversibility
(`reversible` / `time_boxed` / `irreversible`). This is the authority for what the UI shows and what the Executor
permits. **Reversibility is never inferred by the model** — it is a property of the integration.

| Implementation | Status | Notes |
|---|---|---|
| `SimulatedConnector` | **Ships** | Deterministic seeded workspace; reads, writes, and undo are genuinely executed against a local store, so the outcome diff is truthful |
| `GoogleConnector` | Designed, env-gated | Same interface; excluded from the MVP per ADR-006 |

**Honesty rule (enforced in `CLAUDE.md`):** the active connector's name is rendered in the UI header at all times,
and simulated data is never described as live.

---

## 8. Data flow of a run

```mermaid
flowchart TD
    G["Goal text"] --> I["INTERPRET · LLM<br/>→ StructuredGoal"]
    I --> R["RETRIEVE · deterministic<br/>connector fetch + entity graph + memory<br/>→ ContextBundle"]
    R --> P["PLAN · LLM<br/>→ DraftPlan with citations"]
    P --> GR["GROUND · deterministic<br/>resolve every citation<br/>compute confidence & blast radius<br/>apply standing decisions"]
    GR --> A{"AWAIT APPROVAL<br/>human"}
    A -->|approved| E["EXECUTE · deterministic<br/>connector.execute, retries, undo tokens"]
    A -->|all rejected| C["CLOSED"]
    E --> V["VERIFY · deterministic<br/>expected vs actual"]
    V --> L["LEARN · LLM-proposed, human-confirmed<br/>→ StandingDecision offer"]
    L --> D["DONE"]

    style I fill:#2a1a2e,stroke:#b06bff,color:#fff
    style P fill:#2a1a2e,stroke:#b06bff,color:#fff
    style L fill:#2a1a2e,stroke:#b06bff,color:#fff
    style A fill:#2e2a1a,stroke:#c9a227,color:#fff
```

Purple = model calls. **Three, and only three.** Everything else is ordinary, testable, deterministic code — which
is why the system is fast, cheap, debuggable, and honest.

---

## 9. Security architecture

Detailed in `docs/07-SECURITY-MODEL.md`. Summary:

| Concern | Decision |
|---|---|
| Passwords | Argon2id via `argon2-cffi` |
| Access token | JWT, 10 min, **in browser memory only** |
| Refresh token | JWT, 7 days, `HttpOnly; Secure; SameSite=Lax` cookie, rotated on use, family revoked on reuse |
| Transport | Bearer header — never a token in a URL, including SSE |
| Authorisation | Every row is scoped by `user_id` **in the repository**, not in the route |
| Input | Pydantic on every request; strict field constraints |
| Output | No raw model text into the DOM as HTML; server never returns stack traces |
| SQL | ORM only; no string-built SQL anywhere |
| Rate limiting | `slowapi` on auth and run-creation endpoints |
| Secrets | `.env` only, never logged, never returned; `.env` is git-ignored and `.env.example` holds no real values |
| Headers | CSP, `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options: DENY` |
| CORS | Explicit origin allow-list from config, credentials enabled |

---

## 10. Observability

Structured JSON logs, one line per event, always carrying `request_id` and — inside a run — `run_id` and `stage`.

Recorded per stage: duration, model used, key index, token counts, retry count, outcome.
Recorded per key: request count, failures by class, cooldown events.

`GET /api/v1/system/providers` exposes key-pool health **in development only**. It is never enabled in a deployed
configuration, because key health is operational information.

No metrics server, no tracing backend, no dashboards. For a single-node hackathon system these would be
infrastructure we maintain rather than signal we use.

---

## 11. Error taxonomy

Every error is one of these. Each carries a stable `code` string the frontend can branch on.

| Class | HTTP | Retryable | User sees |
|---|---|---|---|
| `ValidationError` | 422 | no | Which field, and what is wrong with it |
| `AuthError` | 401 | no | "Sign in again" |
| `ForbiddenError` | 403 | no | "You don't have access to that" |
| `NotFoundError` | 404 | no | "That's no longer here" |
| `ConflictError` | 409 | no | "This changed while you were deciding" |
| `RateLimitError` | 429 | yes | "Too many requests — try in a moment" |
| `ProviderTransientError` | 503 | yes, auto | Nothing — retried internally |
| `ProviderQuotaError` | 503 | yes, auto | Nothing — key rotated internally |
| `ProviderFatalError` | 502 | no | "Praxis can't reach its reasoning service. Your work is safe." |
| `ConnectorError` | 502 | sometimes | "Couldn't reach {source}. Here's what did work." |
| `ApprovalViolationError` | 409 | no | "That action wasn't approved" — indicates a bug; alerts loudly in logs |
| `ExecutionError` | 200 (per-action) | sometimes | Per-card failure with a Retry |
| `ConfigurationError` | — | no | Fails at startup, never at request time |

**`ApprovalViolationError` is a tripwire.** If the Executor is ever handed an unapproved action, that is a
correctness bug in the core promise of the product, and it is logged at error level with the full run context.

---

## 12. Performance targets

| Path | Target | How |
|---|---|---|
| Backend cold start | < 2 s | No heavy imports at module scope; provider probe is async and non-blocking |
| `GET /workspace/summary` | < 80 ms | Single query, indexed, no model call |
| `POST /runs` → first SSE frame | < 300 ms | Row created and stream opened before any model call |
| Full run to `plan.ready` | 3–6 s | 2 model calls; retrieval is deterministic |
| Decision → execution visible | < 100 ms | Optimistic UI, reconciled by the stream |
| Frontend bundle (initial) | < 200 KB gzip | Route-level splitting; Framer Motion only where used |

SQLite runs in WAL mode with `foreign_keys=ON`. Indexes are specified in `docs/05-DATA-MODEL.md`.

---

## 13. Deployment

```bash
# backend
cp .env.example .env        # add at least one GEMINI_API_KEY
uv sync && alembic upgrade head && uv run uvicorn app.main:app

# frontend
pnpm install && pnpm dev
```

Two commands per side, no manual code edits, no external services. The database is a file. Seeding the demo
workspace is idempotent and runs on first login.

---

## 14. Testability

| Layer | Approach |
|---|---|
| Repositories | In-memory SQLite, real schema |
| Services | Repositories injected |
| Runtime stages | **`FakeLLMProvider` returning recorded fixtures** — the whole engine is testable with zero network |
| Provider layer | Key rotation, cooldown, quota, fallback and recovery are unit-tested against a fake transport. This is the highest-value test suite in the repo, because it is the code most likely to be exercised by a hostile demo environment. |
| Connectors | `SimulatedConnector` is itself deterministic and directly assertable |
| API | `httpx.AsyncClient` against the app; contract-shape assertions |
| Frontend | Vitest for the SSE parser and decision reducers; no heavyweight E2E in a 10-hour build |

Dependency injection is done through FastAPI's `Depends` and constructor arguments. No DI framework.
