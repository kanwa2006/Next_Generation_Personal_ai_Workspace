# Repository Structure

Every directory below exists because something concrete would break without it. Directories proposed "in case they
are useful later" were removed during review — the `shared/`, `agents/`, and `assets/` folders suggested in the
brief are among them, and §4 explains why.

---

## 1. Tree

```
praxis/
├── CLAUDE.md                       # the constitution — read first
├── README.md                       # run it in two commands
├── .env.example                    # every configurable value, no real secrets
├── .gitignore
├── docs/
│   ├── 00-ARCHITECTURE-REVIEW.md   … 12-DEMO-SCRIPT.md
│   └── adr/ADR-001 … ADR-014
├── scripts/
│   ├── verify.py                   # architecture + security lint (the boundary enforcer)
│   └── seed_demo.py                # reseed the demo workspace
│
├── backend/
│   ├── pyproject.toml              # uv-managed
│   ├── alembic.ini
│   ├── alembic/versions/           # exactly ONE baseline revision
│   ├── app/
│   │   ├── main.py                 # app factory, lifespan, router mount
│   │   ├── core/
│   │   │   ├── config.py           # Settings — the ONLY reader of os.environ
│   │   │   ├── security.py         # argon2 + JWT
│   │   │   ├── errors.py           # taxonomy + handlers
│   │   │   ├── logging.py          # structured logs + redaction
│   │   │   └── deps.py             # FastAPI dependencies
│   │   ├── db/{session,base}.py
│   │   ├── models/                 # user, source_item, entity, run, action, decision, memory
│   │   ├── schemas/                # Pydantic request/response — never reused as ORM
│   │   ├── repositories/           # ALL database access
│   │   ├── services/               # auth, workspace, memory, ledger
│   │   ├── ports/
│   │   │   ├── llm.py              # LLMProvider protocol
│   │   │   └── connector.py        # WorkspaceConnector protocol
│   │   ├── providers/
│   │   │   ├── manager.py          # model chain, retry, fallback, startup probe
│   │   │   ├── keypool.py          # discovery, rotation, health, cooldown
│   │   │   └── gemini.py           # ⚠ the ONLY file importing google-genai
│   │   ├── connectors/
│   │   │   ├── simulated/
│   │   │   │   ├── connector.py
│   │   │   │   └── fixtures/*.json # the seeded workspace
│   │   │   └── google/             # env-gated, post-MVP
│   │   ├── runtime/
│   │   │   ├── engine.py           # the state machine
│   │   │   ├── state.py            # RunState
│   │   │   ├── events.py           # in-process event bus
│   │   │   ├── stages/             # interpret · retrieve · plan · ground · execute · verify · learn
│   │   │   ├── prompts/            # versioned templates, one per stage
│   │   │   ├── scoring.py          # retrieval ranking
│   │   │   └── confidence.py       # the computed-confidence formula
│   │   └── api/v1/                 # auth · workspace · runs · memory · ledger · system
│   └── tests/
│       ├── conftest.py             # in-memory DB, FakeLLMProvider
│       ├── test_providers/         # ⭐ highest-value suite: rotation, cooldown, quota, fallback
│       ├── test_runtime/           # each stage, with fixtures — zero network
│       ├── test_api/               # contract shapes
│       └── test_security/          # authz, approval guard, injection resistance
│
└── frontend/
    ├── package.json                # pnpm
    ├── vite.config.ts
    ├── index.html
    └── src/
        ├── main.tsx
        ├── app/                    # router, providers, error boundary
        ├── design/                 # ⚠ owned by Experience Architect
        │   ├── tokens.css          # single source of colour, space, type
        │   ├── fonts/              # self-hosted — no CDN
        │   └── primitives/         # Button, Card, Drawer, Skeleton, Field, Badge
        ├── features/
        │   ├── auth/
        │   ├── workspace/          # attention list, goal bar
        │   ├── run/                # ⭐ the product
        │   │   ├── RunPage.tsx
        │   │   ├── phases/         # Orchestrating · Deciding · Executing · Outcome · Learning
        │   │   ├── Brief/          # narrative, footnotes, evidence drawer
        │   │   ├── ActionDeck/     # cards, decisions, blast radius, undo
        │   │   └── useRunStream.ts
        │   ├── ledger/
        │   └── memory/
        ├── lib/
        │   ├── api.ts              # typed client — the only place fetch is called
        │   ├── auth.ts             # in-memory access token + refresh interceptor
        │   └── sse.ts              # SSE frame parser
        ├── stores/runStream.ts     # Zustand — live run only
        └── types/api.ts            # GENERATED from OpenAPI; never hand-edited
```

---

## 2. Why each top-level directory exists

| Directory | Exists because | Delete it and… |
|---|---|---|
| `docs/` | Documentation is a deliverable and a judging input | We lose 10% of the rubric and every teammate re-derives the design |
| `docs/adr/` | Every major decision must record its alternatives | Six months later nobody knows why SSE, not WebSockets |
| `scripts/` | Architecture rules must be checked mechanically | Boundaries decay by hour 6 |
| `backend/app/ports/` | The two interfaces that make the system extensible | Business logic couples to Gemini and to one data source |
| `backend/app/runtime/` | The goal engine is the product | There is no product |
| `backend/app/connectors/` | Data sources must be swappable | The simulated workspace becomes load-bearing forever |
| `frontend/src/design/` | One owner for tokens prevents five shades of grey | Visual drift within three hours |
| `frontend/src/features/run/` | The single most important surface | There is no demo |
| `backend/tests/test_providers/` | Key rotation is the code most likely to be exercised by a hostile demo | The demo dies on a quota error |

---

## 3. Ownership

One owner per directory. No exceptions. Full matrix in `CLAUDE.md §4`.

| Path | Owner |
|---|---|
| `docs/00,01,09,11,12` | Product Steward |
| `docs/02`, `frontend/src/design/**` | Experience Architect |
| `docs/03,04,05,06,08`, `docs/adr/**`, `scripts/verify.py` | System Architect |
| `backend/app/{core,db,models,schemas,repositories,services,api}/**` | Platform Engineer |
| `backend/app/{runtime,providers,connectors,ports}/**` | Runtime Engineer |
| `frontend/src/**` except `design/` | Interface Engineer |
| `backend/tests/**`, `scripts/verify.py` (co-review) | Assurance Engineer |
| `docs/07-SECURITY-MODEL.md` | System Architect (Gate S) |

---

## 4. Rejected structure (and why)

| Proposed | Verdict | Reason |
|---|---|---|
| `agents/` at repo root | **Removed** | Development agents are an orchestration concept in `CLAUDE.md`, not code. Runtime stages live in `backend/app/runtime/stages/`. A top-level `agents/` folder would imply the product ships agents it does not have. |
| `shared/` for cross-cutting types | **Removed** | Types flow one way: backend OpenAPI → generated frontend types. A hand-maintained shared folder is a second source of truth that silently drifts. |
| `config/` at repo root | **Removed** | Configuration is `.env` plus `core/config.py`. A config directory invites config files, which invite config that is not in `.env`, which breaks "configuration only". |
| `assets/` at repo root | **Removed** | Fonts live with the design system that owns them. Presentation assets are not source. |
| `backend/app/utils/` | **Removed** | A `utils` folder is where single-responsibility goes to die. Helpers live beside their only caller until a second caller justifies moving them. |
| `frontend/src/hooks/` (global) | **Removed** | Hooks belong to the feature that uses them. A global hooks folder becomes a dumping ground by hour 4. |
| `frontend/src/components/` (global) | **Removed** | Two categories only: `design/primitives` (owned, reusable, generic) and feature-local components. A third category always turns into "everything else". |

---

## 5. `scripts/verify.py` — mechanically enforced rules

Run before every commit and as the final gate. It fails the build on:

| # | Check |
|---|---|
| 1 | `os.environ` read outside `core/config.py` |
| 2 | `google.genai` imported outside `providers/gemini.py` |
| 3 | `sqlalchemy` session used outside `repositories/` |
| 4 | `fastapi` imported inside `services/` or `runtime/` |
| 5 | Circular imports anywhere in `backend/app` |
| 6 | `dangerouslySetInnerHTML` anywhere in `frontend/src` |
| 7 | Raw SQL string interpolation |
| 8 | `TODO`, `FIXME`, `XXX`, `console.log`, `print(` in shipped code |
| 9 | High-entropy strings that look like committed secrets |
| 10 | Hand-edits to `frontend/src/types/api.ts` (checksum against a fresh generation) |
| 11 | More than one Alembic revision |

Rule 11 is a design-freeze tripwire: a second migration means the frozen schema changed, which requires an ADR.

---

## 6. Naming conventions

| Thing | Convention | Example |
|---|---|---|
| Python module | `snake_case`, singular | `action_repository.py` |
| Python class | `PascalCase` | `ProviderManager` |
| Runtime stage | `<Verb>Stage` | `GroundStage` |
| Pydantic schema | `<Noun><Request\|Response>` | `RunCreateRequest` |
| React component | `PascalCase.tsx`, one per file | `ActionCard.tsx` |
| React hook | `use<Thing>.ts` | `useRunStream.ts` |
| CSS token | `--px-<category>-<name>` | `--px-color-surface-raised` |
| Env var | `PRAXIS_<AREA>_<NAME>`; provider keys `<PROVIDER>_API_KEY[_n]` | `PRAXIS_MODEL_FAST` |
| Error code | `SCREAMING_SNAKE` | `DECISION_TOO_LATE` |
| Test | `test_<unit>_<condition>_<expectation>` | `test_keypool_rotates_after_quota_error` |

---

## 7. Git discipline

- Small commits, each leaving the repository runnable.
- Conventional prefixes: `feat:` `fix:` `docs:` `refactor:` `test:` `chore:`.
- Commit subject names the slice: `feat(run): action deck with per-card decisions`.
- **Never commit:** `.env`, `*.db`, `node_modules`, `__pycache__`, build output.
- `scripts/verify.py` passes before every push.
- A broken `main` is stopped work for the whole team until it is green.
