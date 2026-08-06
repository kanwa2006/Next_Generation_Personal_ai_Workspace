# ADR-001 — Modular monolith, not microservices

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** System Architect

## Context
The system has an API, a goal engine, an AI provider layer, a workspace connector layer, and persistence. The brief
suggested a folder-per-concern layout (`frontend/`, `backend/`, `agents/`, `shared/`, `config/`, `assets/`), which
implicitly invites a distributed shape.

## Decision
A **modular monolith**: one FastAPI process, one React app, one SQLite file. Modularity is enforced by module
boundaries, ports, and a mechanical import linter — not by network calls between our own code.

Top-level `agents/`, `shared/`, `config/`, and `assets/` directories are **not created**.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Microservices (planner / executor / provider as services) | No independent scaling axis, no independent deploy cadence, single user per session. Buys distributed failure modes and network latency; sells nothing. |
| Serverless functions | Cold starts destroy the < 300 ms first-feedback target; a run holds state across ~6 seconds. |
| Single-file backend | Fast for 2 hours, unreviewable by hour 6. Fails the "production repository" quality bar. |
| Separate `agents/` package | Development agents are an orchestration concept in `CLAUDE.md`, not code. A top-level folder would imply the product ships agents it does not have. |
| `shared/` types package | Types flow one way: backend OpenAPI → generated frontend types. A hand-maintained shared folder is a second source of truth that drifts silently. |

## Trade-offs
- **Gain:** one process to run and debug, no serialisation between components, atomic refactors, trivial deployment.
- **Cost:** cannot scale one component independently. Irrelevant at this scale, and the port boundaries make a
  future extraction mechanical rather than a rewrite.
- **Risk:** module boundaries decay under time pressure. Mitigated by `scripts/verify.py` failing the build on
  boundary violations — enforcement is mechanical, not cultural.

## Consequences
- Dependencies point one direction: `api → runtime → services → repositories → models`, plus `runtime → ports`.
- `scripts/verify.py` enforces: no `os.environ` outside `core/config.py`; no SDK import outside `providers/gemini.py`;
  no SQLAlchemy session outside `repositories/`; no `fastapi` import inside `services/` or `runtime/`; no cycles.
- Any new folder must justify itself in `docs/08-REPOSITORY-STRUCTURE.md §2`.

## Future
If a component ever needs independent scaling, the port boundaries (`LLMProvider`, `WorkspaceConnector`) are the
natural seams. Extraction becomes "put an HTTP client behind the existing interface" rather than an architectural
rewrite.
