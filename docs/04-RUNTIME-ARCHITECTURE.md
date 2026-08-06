# Runtime Architecture — The Goal Engine

**Status:** Frozen. The stage sequence is a frozen contract.

---

## 1. The central claim

The runtime is **not** a conversation engine and **not** a swarm of agents. It is a deterministic state machine with
three narrow reasoning steps inside it.

The supplied brief proposed roughly ten runtime agents. Seven of those responsibilities need no model at all:
retrieval is ranking, approval is a state machine, execution is a job runner, verification is an assertion.
Calling them agents would be vocabulary, not capability — and it would make the system slower, costlier, less
testable, and less trustworthy.

> **We can name every point at which Praxis talks to a model: Interpret, Plan, Learn. Nothing else does.**

That sentence is the technical-architecture answer. It is worth more than any agent count.

---

## 2. The eight stages

```mermaid
stateDiagram-v2
    direction TB
    [*] --> INTERPRET

    INTERPRET: INTERPRET · 🧠 LLM
    RETRIEVE: RETRIEVE · ⚙ deterministic
    PLAN: PLAN · 🧠 LLM
    GROUND: GROUND · ⚙ deterministic
    AWAIT_APPROVAL: AWAIT_APPROVAL · 👤 human
    EXECUTE: EXECUTE · ⚙ deterministic
    VERIFY: VERIFY · ⚙ deterministic
    LEARN: LEARN · 🧠 proposed, 👤 confirmed

    INTERPRET --> RETRIEVE
    RETRIEVE --> PLAN
    PLAN --> GROUND
    GROUND --> AWAIT_APPROVAL
    AWAIT_APPROVAL --> EXECUTE: ≥1 approved
    AWAIT_APPROVAL --> CLOSED: all rejected
    AWAIT_APPROVAL --> CLOSED: cancelled
    EXECUTE --> VERIFY
    VERIFY --> LEARN
    LEARN --> DONE

    INTERPRET --> FAILED
    RETRIEVE --> FAILED
    PLAN --> DEGRADED: plan unusable
    DEGRADED --> AWAIT_APPROVAL: context-only brief
    GROUND --> FAILED: zero claims survive

    DONE --> [*]
    CLOSED --> [*]
    FAILED --> [*]
```

Transitions are one-way. A run never re-enters an earlier stage — re-running creates a **new run** that references
its parent. This makes the Ledger meaningful: every run is an immutable episode.

---

## 3. Stage contracts

### INTERPRET 🧠
| | |
|---|---|
| Purpose | Turn free text into a structured goal. Nothing else. |
| Input | `goal_text`, current time, user's active projects (from memory) |
| Output | `StructuredGoal { intent, subject_entities[], time_window, deliverables[], ambiguities[] }` |
| Model tier | `fast` |
| Failure | Retry once at temperature 0. Then fall back to a keyword-extraction interpretation and continue with reduced confidence — a run must not die here. |
| Forbidden | Proposing actions. Reading the connector. Writing anything. |

`ambiguities[]` is the honest exit: if the goal is genuinely unclear, the Brief opens by saying what it assumed,
rather than the system silently guessing.

### RETRIEVE ⚙
| | |
|---|---|
| Purpose | Assemble relevant context. Deterministic, no model. |
| Input | `StructuredGoal`, memory, standing decisions |
| Output | `ContextBundle { items[], entities[], edges[], memory[], standing_decisions[] }` |
| Method | Connector fetch over the goal's time window → candidate scoring → top-K (config, default 20) |
| Scoring | `0.35·entity_overlap + 0.25·recency + 0.20·keyword_match + 0.15·participant_overlap + 0.05·thread_continuity` — weights in config, tuned against the seeded workspace |
| Budget | Hard cap on characters passed to PLAN; over-budget items are truncated at item boundaries, never mid-record |

**The entity graph is where the "cross-application intelligence" actually comes from.** Items are linked to people,
projects, documents, and threads; edges let retrieval reach an artifact that shares *no keywords* with the goal —
for example, a document that is only connected because the same person appears on both the thread and the meeting.
That is a relationship no keyword search finds, and it is the demo's key beat.

### PLAN 🧠
| | |
|---|---|
| Purpose | Produce a brief and a set of proposed actions, with citations. |
| Input | `StructuredGoal` + `ContextBundle` + connector capability manifest + standing decisions |
| Output | `DraftPlan { summary_claims[], actions[], risks[], alternatives[], assumptions[] }` |
| Model tier | `balanced`, structured output with a strict schema |
| Constraint | Every `claim` **must** carry `source_item_ids[]`. Every `action` must name an action kind the connector actually supports. Drafted content (email bodies, agendas) is produced **here**, so drafting costs no extra call. |
| Failure | One retry at temperature 0 → otherwise `DEGRADED`: a context-only brief with no actions, presented honestly |
| Forbidden | Executing. Deciding reversibility. Assigning confidence. |

The connector capability manifest is passed in so the model cannot propose an action the system cannot perform.
Impossible proposals are a trust failure, and this removes the entire class.

### GROUND ⚙ — *the trust gate*
| | |
|---|---|
| Purpose | Make evidence a property of the system rather than a promise. |
| Input | `DraftPlan` + `ContextBundle` |
| Output | `GroundedPlan` — claims bound to real evidence, actions annotated |

Deterministic steps, in order:

1. **Citation resolution.** Every `source_item_id` must exist *and* have been present in the retrieved bundle.
   Unresolvable citations are stripped.
2. **Claim demotion.** A claim left with zero valid citations becomes `unverified` and renders greyed and marked —
   it is never silently deleted, because hiding the system's uncertainty is worse than showing it.
3. **Action validation.** Any action whose kind is unsupported by the connector is dropped and logged.
4. **Reversibility annotation.** Taken from the **connector's capability manifest**, never from the model.
5. **Blast radius.** Computed from the action payload's entity references: what it touches, and what it explicitly
   does not.
6. **Standing-decision filter.** Actions violating an active rule are suppressed, and the Brief states that a rule
   suppressed them — the user must be able to see their own policy working.
7. **Confidence computation** (see §4).

If **zero** claims survive grounding, the run fails honestly rather than presenting a groundless brief.

### AWAIT_APPROVAL 👤
| | |
|---|---|
| Purpose | The human decides. |
| Verdicts | `approve` · `reject` · `modify` (payload edited, then approved) · `defer` |
| Rules | Nothing executes without a recorded decision. `irreversible` actions are excluded from bulk approval. A `modify` records both the original and the edited payload. |
| Persistence | Every decision is written to the Ledger with the evidence **frozen as it stood at decision time** |

### EXECUTE ⚙
| | |
|---|---|
| Purpose | Perform approved actions. Nothing more. |
| Guard | Re-reads the decision record from the database before each action. An action without a stored `approve` raises `ApprovalViolationError` — a tripwire, logged loudly. |
| Order | Dependency-ordered; independent actions do not block each other |
| Idempotency | Each action carries an `idempotency_key`; the connector must not double-apply |
| Retry | Up to 2 attempts on retryable connector errors, exponential backoff |
| Undo | Reversible actions store an `undo_token` and an expiry |
| Forbidden | **Thinking.** No model calls. No re-planning. If the world changed, it reports a failure — it does not adapt. |

That last rule is the safety property that makes approval meaningful. An executor allowed to improvise makes
approval a formality.

### VERIFY ⚙
| | |
|---|---|
| Purpose | Confirm the intended change actually happened. |
| Method | Re-read the affected artifacts via the connector; compare against the expected post-state |
| Output | Per-action `verified` / `unverified` / `mismatch`; a `mismatch` is surfaced with the undo control adjacent |

### LEARN 🧠→👤
| | |
|---|---|
| Purpose | Convert a repeated correction into a rule the user can read and delete. |
| Trigger | Deterministic pattern detection over the Ledger — the **same action kind with the same verdict twice**. The model is used only to phrase the rule in plain English. |
| Output | At most **one** Standing Decision offer per run |
| Rule | Never written without explicit confirmation. Always revocable. Always visible in `/memory`. |

Detection is deterministic on purpose: a model deciding on its own what to remember about you is exactly the
behaviour that makes AI memory feel invasive.

---

## 4. Confidence, computed

Model self-reported confidence is uncalibrated. We compute it from signals we control:

```
confidence =
      0.35 · min(1, distinct_valid_sources / 3)
    + 0.25 · recency_score(newest_cited_source)
    + 0.25 · citation_validity_rate
    + 0.15 · (1 if no standing-decision conflict else 0.4)
```

Weights live in config. The UI links the number to this formula. Below `PRAXIS_CONFIDENCE_FLOOR` (default 0.45) an
action is still shown but cannot be bulk-approved.

**Why this matters:** `citation_validity_rate` means a plan built on hallucinated sources *mathematically cannot*
present as confident. The trust signal is structural, not stylistic.

---

## 5. RunState — the shared object

One object per run, persisted after every stage. Every stage receives it and returns it; no hidden state exists
anywhere else.

```python
@dataclass
class RunState:
    run_id: str
    user_id: str
    goal_text: str
    stage: Stage
    status: RunStatus
    structured_goal: StructuredGoal | None = None
    context: ContextBundle | None = None
    draft_plan: DraftPlan | None = None
    grounded_plan: GroundedPlan | None = None
    decisions: list[Decision] = field(default_factory=list)
    executions: list[ExecutionRecord] = field(default_factory=list)
    diagnostics: list[StageDiagnostic] = field(default_factory=list)   # timings, model, key index, retries
```

| Stage | Reads | Writes |
|---|---|---|
| INTERPRET | `goal_text` | `structured_goal` |
| RETRIEVE | `structured_goal` | `context` |
| PLAN | `structured_goal`, `context` | `draft_plan` |
| GROUND | `draft_plan`, `context` | `grounded_plan` |
| AWAIT_APPROVAL | `grounded_plan` | `decisions` |
| EXECUTE | `decisions` | `executions` |
| VERIFY | `executions` | `executions[].verification` |
| LEARN | `decisions` (+ historical) | standing-decision offer |

Every stage appends a `StageDiagnostic`. Because state is persisted per stage, a crashed run is resumable and a
completed run is fully reconstructible for the Ledger.

---

## 6. Streaming

The engine publishes to an in-process event bus; the SSE endpoint subscribes per run.

| Event | Payload | UI effect |
|---|---|---|
| `stage.started` | `{stage, label}` | New narration line |
| `stage.progress` | `{stage, detail}` | Sub-line ("mail 6 · calendar 3") |
| `stage.completed` | `{stage, duration_ms, summary}` | Checkmark + real cost |
| `evidence.found` | `{item_id, kind, title}` | Evidence chip fades in |
| `plan.ready` | `{run_id}` | Phase → Deciding |
| `action.status` | `{action_id, status, detail}` | Card transitions in place |
| `run.degraded` | `{reason}` | Honest "limited plan" banner |
| `run.failed` | `{code, message}` | Failure state with recovery |
| `run.completed` | `{summary}` | Phase → Outcome |
| `heartbeat` | `{}` every 15 s | Keeps proxies from closing the stream |

Transport is `fetch()` + `ReadableStream`, not `EventSource`, so the `Authorization` header works normally and no
token appears in a URL (ADR-009). If the stream drops, the client falls back to polling `GET /runs/{id}` — the
stream is an accelerator, never the source of truth.

---

## 7. Failure and recovery, per stage

| Stage | Failure | Recovery | User experience |
|---|---|---|---|
| INTERPRET | Model unavailable | Retry on next key → next model → keyword fallback | Invisible unless all fail |
| RETRIEVE | Connector unreachable | Proceed with the sources that responded | "Couldn't reach Notes. Planned from the other three." |
| PLAN | Invalid JSON / schema violation | One retry at temp 0 → `DEGRADED` | Context-only brief, honestly labelled, retry offered |
| GROUND | All claims unverifiable | `FAILED` | "I couldn't build a plan I can stand behind." — never a fabricated brief |
| EXECUTE | Action fails | 2 retries → mark failed, continue others | Per-card failure with cause and Retry |
| VERIFY | Mismatch | Flag, surface undo | "This may not have applied as intended." |
| LEARN | Model unavailable | Skip silently | Nothing — learning is never load-bearing |

**Principle:** partial success is always preferable to total failure, and honesty about a partial result is always
preferable to a confident complete-looking one.

---

## 8. Cost and latency budget

| Stage | Model calls | Typical |
|---|---:|---|
| INTERPRET | 1 (fast tier) | 0.6–1.2 s |
| RETRIEVE | 0 | 80–150 ms |
| PLAN | 1 (balanced tier) | 2–4 s |
| GROUND | 0 | < 30 ms |
| EXECUTE | 0 | 100–400 ms/action |
| VERIFY | 0 | < 100 ms |
| LEARN | 0–1 (fast tier, only when a pattern fires) | 0.5 s |
| **Total** | **2–3** | **3–6 s to plan.ready** |

Two to three calls per run is what makes free-tier quota survivable across a full demo and a room full of judges
trying it afterwards. An agent-swarm design would have spent ten to fifteen.

---

## 9. Extending the runtime

To add a capability without touching existing business logic:

| Goal | Change required |
|---|---|
| New data source | Implement `WorkspaceConnector`, register it. Retrieval, grounding, and execution are unchanged. |
| New action type | Add it to the connector's capability manifest with a reversibility class. The Deck and Executor pick it up automatically. |
| New model provider | Implement `LLMProvider`, add a prefix to the key-discovery registry. Zero runtime changes. |
| New reasoning step | Add a stage class and one entry in the sequence. Stages are uniform: `RunState → RunState`. |
| Change ranking | Adjust weights in config. No code change. |

Composition over inheritance throughout. Stages are plain classes with a single `run(state) -> state` method, so
each is independently testable with a `FakeLLMProvider` and zero network.
