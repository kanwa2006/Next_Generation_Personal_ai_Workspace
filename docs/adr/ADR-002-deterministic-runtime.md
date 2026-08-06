# ADR-002 — The runtime is a deterministic state machine with three reasoning steps

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** System Architect
**This is the most important decision in the project.**

## Context
The brief proposed roughly ten runtime agents: Goal Understanding, Context Collection, Planning, Memory, Decision
Support, Approval, Execution, Verification, Notification, Learning. The implicit assumption is that a "workspace
operating system" means many autonomous AI components.

## Decision
The runtime is an **eight-stage deterministic state machine**. Exactly **three stages call a model**:

| Stage | Type |
|---|---|
| INTERPRET | 🧠 model |
| RETRIEVE | ⚙ deterministic |
| PLAN | 🧠 model |
| GROUND | ⚙ deterministic |
| AWAIT_APPROVAL | 👤 human |
| EXECUTE | ⚙ deterministic |
| VERIFY | ⚙ deterministic |
| LEARN | 🧠 phrased by model, confirmed by human |

Stages are plain classes with one method: `run(state: RunState) -> RunState`. Transitions are one-way; a run never
re-enters an earlier stage.

## Alternatives considered

| Option | Why rejected |
|---|---|
| ~10 autonomous agents | Seven of those responsibilities need no model. Retrieval is ranking; approval is a state machine; execution is a job runner; verification is an assertion. Naming them agents adds vocabulary, not capability. |
| Single mega-prompt doing everything | Unverifiable, untestable, and impossible to show progress for. Kills the orchestration UX. |
| LangGraph / CrewAI / AutoGen | A framework dependency to express an eight-node linear graph with one human pause. The abstraction cost exceeds the benefit, and debugging goes through someone else's control flow during a 10-hour build. |
| Agents that can loop / replan | Non-deterministic latency, unbounded cost, and — critically — an executor that can improvise makes human approval a formality rather than a control. |

## Trade-offs
- **Gain:** 2–3 model calls per run instead of 10–15 → 3–6 s to plan, survivable free-tier quota, low cost.
- **Gain:** every deterministic stage is unit-testable with zero network. The whole engine runs offline against
  `FakeLLMProvider`.
- **Gain:** we can name every point where the system talks to a model. That is a far stronger technical-architecture
  answer than an agent count.
- **Cost:** cannot handle goals requiring genuinely open-ended iteration. Accepted — that is not this product.
- **Cost:** less impressive-sounding than "multi-agent system". Judged against a rubric that rewards architecture
  over vocabulary, this is a net gain.

## Consequences
- The Executor **must not** make model calls. This is a code rule and a review finding, because it is the property
  that makes approval meaningful.
- Adding a fourth model call requires a new ADR.
- LEARN's pattern detection is deterministic; the model only phrases the rule in English. A model deciding on its own
  what to remember about a user is precisely the behaviour that makes AI memory feel invasive.
- Documentation, the demo, and the codebase all use "stages" and "services", never "agents", for runtime components.

## Future
New stages are additive: implement the interface, add one entry to the sequence. Adding a genuinely agentic
capability later would mean adding a bounded loop *inside* PLAN, never around EXECUTE.
