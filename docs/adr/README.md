# Architecture Decision Records

Every major technical decision in Praxis has an ADR. Each records the **decision**, the **alternatives considered**,
the **trade-offs**, the **reasoning**, the **consequences**, and **future considerations**.

An ADR is not documentation written after the fact — it is the artifact that makes a decision binding. If a decision
is not here, it is not settled.

| # | Decision | Owner | Why it matters |
|---|---|---|---|
| [001](ADR-001-modular-monolith.md) | Modular monolith, not microservices | System Architect | Boundaries enforced by lint, not by network calls |
| [002](ADR-002-deterministic-runtime.md) | **Deterministic state machine with 3 reasoning steps** | System Architect | The most important decision in the project |
| [003](ADR-003-provider-layer.md) | Provider abstraction, automatic key discovery and rotation | Runtime Engineer | Adding a key is a `.env` line; model IDs are volatile and treated as data |
| [004](ADR-004-authentication.md) | In-memory access token + rotating HttpOnly refresh cookie | System Architect | XSS cannot read either token; theft is self-limiting |
| [005](ADR-005-memory-and-standing-decisions.md) | **Structured memory + Standing Decisions, not RAG** | Runtime Engineer | The product's primary differentiator |
| [006](ADR-006-workspace-connectors.md) | Connector interface; simulated workspace ships | Runtime Engineer | Carries an explicit honesty obligation |
| [007](ADR-007-approval-model.md) | Server-enforced approval with reversibility classes | Platform Engineer | The core promise, enforced against `curl` |
| [008](ADR-008-execution-idempotency-undo.md) | Execution: deterministic, idempotent, undoable | Runtime Engineer | The executor cannot think — that is what makes approval real |
| [009](ADR-009-sse-transport.md) | SSE over fetch, not EventSource or WebSocket | Interface Engineer | No credential in any URL |
| [010](ADR-010-frontend-architecture.md) | One Run surface; React Query + Zustand | Interface Engineer | Removes two navigations from the critical path |
| [011](ADR-011-persistence.md) | SQLite + SQLAlchemy + one Alembic baseline | Platform Engineer | The single-baseline rule is a design-freeze tripwire |
| [012](ADR-012-evidence-grounding-confidence.md) | **Grounding gate; computed confidence** | Runtime Engineer | Our strongest technical-architecture argument |
| [013](ADR-013-error-taxonomy.md) | Centralised error taxonomy, one envelope | Platform Engineer | No stack trace ever reaches a user |
| [014](ADR-014-scope-one-workflow.md) | One workflow complete; cut order agreed in advance | Product Steward | Depth over breadth, decided before the pressure |

## Writing a new ADR

Required when changing a frozen contract — the data model, the API, the runtime stage sequence — or adding a
dependency, a model call, or an external integration.

Use this structure: **Context → Decision → Alternatives considered → Trade-offs → Consequences → Future.**

The Alternatives section is the point of the document. An ADR that lists no rejected options has not recorded a
decision; it has recorded a preference.
