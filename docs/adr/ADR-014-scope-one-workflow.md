# ADR-014 — Ship one workflow completely; the cut order is decided in advance

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Product Steward

## Context
Ten hours. A rubric weighted 30% originality and 25% product vision, with only 15% for practical usefulness. The
problem statement itself says: *"A clear product vision with a focused prototype is preferred over broad feature
coverage."*

The default hackathon failure is breadth: eight half-features, none demonstrable end-to-end.

## Decision

**One workflow, complete, end to end**: goal → interpret → retrieve → plan → ground → approve → execute → verify →
learn. Every part of it works, including its failure paths.

**MoSCoW:**

- **Must** — auth · goal capture · the 8-stage engine · `SimulatedConnector` (4 sources) · the Brief with grounded
  footnotes · Action Deck with all four verdicts · execution with undo · outcome · memory + **Standing Decisions** ·
  Ledger · provider layer with key rotation · SSE.
- **Should** — Workspace attention list · ⌘K · evidence drawer · ledger filtering · re-run.
- **Could** — `GoogleConnector` · PDF export · context map visualisation.
- **Won't** — a chat interface · multi-user · mobile · vector DB/RAG · Redis/Celery · WebSockets · settings pages ·
  model or prompt selection · any screen that exists to show the AI did work.

**The cut order is agreed now, so no time is spent deciding later.** The Product Steward may cut unilaterally; cuts
are not debated.

| Order | Cut | Cost |
|---:|---|---|
| 1 | Ledger filtering | none visible |
| 2 | Context map | none |
| 3 | Workspace home → goal bar only | small |
| 4 | Re-run | none for the demo |
| 5 | Ledger page → history inside Memory | moderate |
| 6 | VERIFY stage → assume success | moderate |

**Never cut:** the approval guard · undo · the grounding gate · Standing Decisions · key rotation · failure states.
Each of these *is* a rubric line item.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Three shallow workflows (meeting prep, weekly plan, inbox triage) | Triples prompt and fixture work, and the demo can only show one. The other two are invisible cost. |
| Two workflows to show generality | Generality is demonstrated by the *architecture*, which we can explain in one sentence — not by building the same thing twice. |
| Build breadth first, depth if time allows | Guarantees nothing is finished. The inverse — depth first, breadth if time allows — is strictly safer. |
| Decide cuts when we get there | Under pressure, the cut discussion costs 20 minutes and produces the wrong answer. Deciding now costs nothing. |
| Ship the Brief, skip execution | The most tempting shortcut and the worst. Approval without execution is a mockup; it forfeits the technical-architecture score and the product's whole claim. |

## Trade-offs
- **Gain:** one thing that works completely beats ten that nearly do — on every rubric line, and especially on
  presentation.
- **Gain:** the demo has no dead ends, so no question can expose an unfinished path.
- **Gain:** failure paths get built, because they are Must rather than "if time allows."
- **Cost:** judges may ask "does it only do meeting prep?" The answer is architectural: *the engine is
  goal-agnostic; the Planner is given the connector's capability manifest, not a hardcoded workflow.* We can show
  that in the code.
- **Cost:** less visible surface area. Intentional.

## Consequences
- The Action Deck and the Executor ship in the **same slice** (P7). Never approval first, execution later.
- Any proposed feature must displace a Must, or wait. "It's only 20 minutes" is not an argument — it is how the
  cut list gets consumed.
- The demo script is written *before* the polish phase, so we build toward a known story rather than discovering
  one at the end.
- `CLAUDE.md` rule 10 makes this binding: when time runs short, cut breadth, never depth.

## Future
The second workflow costs a prompt and a fixture set once the engine exists — no architectural change. That is the
correct thing to say when asked about generality, and it is true.
