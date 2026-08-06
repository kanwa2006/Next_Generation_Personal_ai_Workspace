# ADR-007 — Approval as a server-enforced state machine with reversibility classes

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Platform Engineer + System Architect (Gate S)

## Context
The core product promise is *nothing important happens without your approval*. A promise enforced only in the UI is
a demo, not a safety property — it does not survive someone calling the API with `curl`.

## Decision

**Four verdicts:** `approve` · `reject` · `modify` (payload edited, then approved) · `defer`.

**Server-side enforcement.** `POST /runs/{id}/execute` re-reads the `decisions` table for every action id. An action
without a stored `approve` returns `409 NOT_APPROVED` and logs an `ApprovalViolationError` at error level with full
run context. That log line is a **tripwire**: reaching it means a bug in the central promise of the product.

**Three reversibility classes**, taken from the connector capability manifest, never from the model:

| Class | Meaning | Bulk-approvable |
|---|---|---|
| `reversible` | Fully undoable | yes |
| `time_boxed` | Undoable within a window (e.g. 30 min) | yes |
| `irreversible` | Cannot be undone | **no — individual decision required, enforced at the API** |

**Evidence snapshot.** The moment a decision is recorded, the server writes `evidence_snapshot` — the evidence
exactly as it stood at decision time.

**Blast radius**, computed deterministically from the action payload's entity references: what it touches, and what
it explicitly does not.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Confirmation modal ("Are you sure?") | Trains the user to click yes. Conveys no information about consequence. |
| Approve-all only | Removes the granularity that makes approval meaningful. |
| UI-only guard on irreversible actions | Not a safety property. Trivially bypassed. |
| Model-declared reversibility | The model does not know whether the integration supports undo. Reversibility is a property of the connector. |
| Live evidence in the ledger | Shows today's evidence next to yesterday's decision — a rewrite of history, not an audit trail. |
| Auto-approve low-risk actions | Directly contradicts the product thesis, and the "low-risk" classification would itself be a model judgement. |

## Trade-offs
- **Gain:** the promise survives `curl`. The security boundary is real.
- **Gain:** `evidence_snapshot` makes the Ledger answer "why did this happen?" months later — the difference between
  a history list and an audit trail.
- **Gain:** the reversibility classes give the UI something honest to say, and bulk approval something it cannot do.
- **Cost:** a JSON snapshot per decision. Storage is irrelevant at this scale.
- **Cost:** more decisions for the user. Mitigated by Standing Decisions (ADR-005), which is precisely why that
  feature exists.

## Consequences
- `decisions` and `executions` are **append-only**. No update or delete path exists in code or in the API.
- `modify` stores both `original_payload` and `final_payload`. What the system proposed and what the human changed
  are both part of the record.
- An action already `executing` or `done` returns `409 DECISION_TOO_LATE`.
- Cancel is valid while `running` or `awaiting_approval`, and **never during `executing`** — a half-cancelled
  execution is worse than a completed one.
- The Executor makes no model calls (ADR-002). An executor that could improvise would make approval a formality.

## Future
Delegated approval ("auto-approve reversible actions for project X") is a natural extension — but it must be
expressed as a **Standing Decision the user wrote and can revoke**, never as a system default.
