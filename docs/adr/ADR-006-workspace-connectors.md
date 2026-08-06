# ADR-006 — Connector interface with a simulated workspace as the shipped implementation

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Runtime Engineer
**This decision has an honesty obligation attached. See Consequences.**

## Context
The product needs to read and write mail, calendar, documents, and notes. The brief assumes real Google Workspace
integration.

Two facts govern this decision:
1. Google OAuth for restricted scopes (Gmail read/send, Drive) requires app verification — days, not hours.
   Unverified apps are limited to test users behind a warning screen, and a token refresh failure on stage ends the
   demo.
2. The problem statement says explicitly: *"The focus is on improving how work is completed rather than simply
   integrating multiple AI APIs."* Integration count is **not on the rubric**.

## Decision
Define `WorkspaceConnector`:

```python
class WorkspaceConnector(Protocol):
    def capabilities(self) -> ConnectorCapabilities: ...
    def fetch(self, since: datetime, kinds: list[ItemKind]) -> list[SourceItem]: ...
    def execute(self, action: Action) -> ExecutionResult: ...
    def undo(self, undo_token: str) -> None: ...
```

Ship **`SimulatedConnector`**: a deterministic seeded workspace of ~40 items with **real reads, real writes, and
real undo**. Approving "send this email" genuinely creates a sent item, so the what-changed diff is truthful rather
than staged.

`GoogleConnector` is designed against the same interface, gated behind env vars, and excluded from the MVP.

`ConnectorCapabilities` declares, per action kind, whether it is supported and its reversibility class
(`reversible` / `time_boxed` / `irreversible`). **This is the sole authority for reversibility — never the model.**

## Alternatives considered

| Option | Why rejected |
|---|---|
| Real Google OAuth for the demo | Verification timeline exceeds the hackathon. Live OAuth failure is an unrecoverable stage risk. Scores zero additional rubric points. |
| Hardcoded fake data in the frontend | Dishonest and architecturally worthless. No interface, no extensibility story, no real execution. |
| Mock that returns canned responses without persisting | Execution would be theatre. The outcome diff must be a real diff. |
| IMAP/CalDAV against a throwaway account | More moving parts than Google OAuth, and still a live network dependency on stage. |
| Ship simulated but present it as real | **Rejected on integrity grounds.** Also strictly worse tactically: judges respect a clean interface boundary far more than a discovered pretence. |

## Trade-offs
- **Gain:** zero network dependency for the workspace. The demo cannot fail on OAuth.
- **Gain:** deterministic fixtures make the whole engine reproducibly testable.
- **Gain:** we can plant the discoverable connection the demo depends on — an unfulfilled commitment, an unshared
  document, and a dependent agenda item, reachable only by traversing the entity graph.
- **Cost:** practical-usefulness score is capped, because it is not live data. Accepted, and honestly disclosed.
- **Cost:** `GoogleConnector` remains unproven against a real API.

## Consequences — the honesty obligation
1. `GET /auth/me` returns `workspace.label`. The UI header renders it at all times. The client never hardcodes the
   label — the honesty rule is enforced by the API, not by frontend discipline.
2. Nobody on the team describes simulated data as live, in the app, in the README, or on stage.
3. The demo script contains the exact disclosure sentence, said **unprompted** at the outcome beat:
   *"That workspace is simulated for today, behind a real connector interface — swapping in Gmail is a config change,
   not a rewrite."*
4. Writes mutate `source_items`, so the outcome diff is genuinely real.
5. Fixture dates are generated relative to "today" at seed time, so the demo never goes stale.

## Future
`GoogleConnector` implements the same four methods. Retrieval, grounding, approval, execution, and verification are
untouched. Adding a source is one file plus a capability manifest.
