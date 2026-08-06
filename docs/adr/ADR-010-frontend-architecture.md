# ADR-010 — One Run surface; React Query for server state, Zustand for the live stream

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Interface Engineer + Experience Architect

## Context
Two decisions are recorded here because they are entangled: the shape of the primary surface, and who owns state.

The brief proposed separate Planning, Approval, Execution, and Completion screens, following the principle "every
screen answers one question."

## Decision

### 1. The Run is a single surface with five phases
`/run/:id` never changes URL. Nothing unmounts. Phases transform in place:
`Orchestrating → Deciding → Executing → Outcome → Learning`.

Layout during Deciding: **left = the Brief** (narrative, serif, 68ch measure), **right = the Action Deck**
(instrument, sans). The evidence drawer is an overlay, **not a route** — verifying a claim must never cost the user
their place.

Four routes total: `/`, `/run/:id`, `/ledger`, `/memory`.

### 2. State ownership

| State | Owner | Why |
|---|---|---|
| Server data (runs, ledger, memory, workspace) | **React Query** | Caching, revalidation, retries and staleness are solved problems |
| Live run stream | **Zustand**, one small store | High-frequency SSE events would thrash the query cache |
| Form / local UI | `useState` | No ceremony for local concerns |
| Access token | Module-scoped variable in `lib/auth.ts` | Never in a store that could be serialised or persisted |

Types are **generated** from the backend OpenAPI schema into `types/api.ts`. Hand-editing it fails `verify.py`.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Separate plan / approve / execute screens | The principle is right; the application is wrong. Plan → approve → execute is **one continuous decision**. Three navigations force the user to rebuild context twice and kill demo momentum. The single surface removes two navigation steps from the critical path — the biggest "feels premium" win available. |
| Evidence drawer as a route | Loses scroll position and deck state. Verification would cost more than the claim is worth. |
| Redux / Redux Toolkit | Boilerplate for state that React Query already models better. |
| Zustand for everything | Reimplements caching, revalidation, and request de-duplication by hand. |
| React Query for the stream too | SSE events arrive several times per second; forcing them through the query cache causes unnecessary re-renders and cache churn. |
| Context providers for server state | Re-renders the tree on every change; no caching story. |
| Hand-written API types | Guarantees frontend/backend drift, discovered late, at integration time. |

## Trade-offs
- **Gain:** the user's eyes never re-find anything between reading and deciding. Approving does not navigate — cards
  animate into execution state where they already are.
- **Gain:** two state systems with a crisp boundary, instead of one system doing both jobs badly.
- **Gain:** contract drift becomes a TypeScript error rather than a runtime bug.
- **Cost:** `RunPage` is the most complex component in the app. Mitigated by extracting each phase into its own
  component under `features/run/phases/`.
- **Cost:** two state libraries to learn. The boundary is one sentence, so this is cheap.

## Consequences
- Route-level code splitting; `RunPage` is prefetched from the Workspace on goal-bar focus.
- Decisions are optimistic and reconciled by the stream; the server is authoritative on conflict.
- All colour, spacing, and type come from `design/tokens.css`. A raw hex value in a component is a review finding.
- Framer Motion is imported only in components that animate, to protect the bundle budget.
- The mobile layout stacks Brief above Deck with decisions sticky at the bottom. Still one surface.

## Future
If a fifth surface is ever proposed, it must displace one of the four. `CLAUDE.md §4` gives the Experience Architect
the obligation to escalate rather than add.
