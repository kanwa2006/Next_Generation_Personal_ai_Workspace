# Risk Register

Ordered by expected damage. Every risk has a named owner, a prevention, and a recovery that can be executed
*during* the demo if necessary.

---

## Critical — these end the demo

### R1 · Free-tier quota exhausted mid-demo
**Owner:** runtime-engineer
**Impact:** Fatal. No plan, no product.
**Likelihood:** Medium — free tiers are shared, and judges may run it themselves afterwards.

| | |
|---|---|
| **Prevention** | Multiple keys in `.env` (discovery is automatic) · round-robin with cooldown · only **2–3 model calls per run** · run-creation rate limit · pre-warm the pool 10 minutes before the demo |
| **Detection** | `/system/health` reports `provider: degraded`; a pre-demo checklist item verifies pool state |
| **Recovery** | **Golden-run replay mode.** A recorded run is stored as a fixture; `PRAXIS_REPLAY_RUN=<id>` replays it with real timing and zero network. Presented honestly if used: *"I'm running this from a recorded session because the venue network is unreliable."* |

### R2 · Venue network hostile or absent
**Owner:** assurance-engineer
**Impact:** Fatal without preparation.

| | |
|---|---|
| **Prevention** | Everything runs on localhost · fonts and assets self-hosted, zero CDN · no external calls except Gemini |
| **Recovery** | Replay mode requires no network at all. Rehearse the demo once with Wi-Fi switched off. |

### R3 · The Run surface isn't finished by hour 8
**Owner:** product-steward
**Impact:** Fatal — it is the product.

| | |
|---|---|
| **Prevention** | P7 gets the largest block and the critical-path flag · Action Deck and Executor ship in the same slice · cut order is pre-agreed so no time is lost debating |
| **Detection** | The P6 checkpoint at hour 5. If a grounded plan is not rendering as JSON by then, cut P8/P9 immediately. |
| **Recovery** | Ship Run + Ledger only. Workspace degrades to a goal bar. The demo story survives intact. |

---

## High — these cost rubric points

### R4 · Model returns an unusable plan
**Owner:** runtime-engineer
**Impact:** The run stalls; the demo looks broken.

| | |
|---|---|
| **Prevention** | Structured output against a strict schema · one retry at temperature 0 · connector capability manifest passed in so impossible actions cannot be proposed |
| **Recovery** | `DEGRADED` status: a context-only brief, honestly labelled, with a retry. Partial value beats a dead end — and handling it visibly *demonstrates* the failure architecture rather than hiding it. |

### R5 · Scope creep — someone adds a chat box
**Owner:** product-steward
**Impact:** Directly attacks the 30% originality score.

| | |
|---|---|
| **Prevention** | "No chat box" is rule #1 in `CLAUDE.md` · the Product Steward may cut unilaterally, without debate |
| **Recovery** | Delete it. There is no version of this product that is improved by a chat box. |

### R6 · Grounding gate is too strict — the Brief looks empty
**Owner:** runtime-engineer
**Impact:** The trust feature makes the product look incapable.

| | |
|---|---|
| **Prevention** | Tune thresholds against the seeded workspace during P6, not on stage · fixtures contain unambiguous, citable facts |
| **Detection** | A run producing fewer than 3 verified claims is a tuning signal |
| **Recovery** | Render `unverified` claims greyed rather than dropping them. An honest partial brief still tells the story — and arguably tells it better. |

### R7 · Visual polish consumes engine time
**Owner:** experience-architect
**Impact:** A pretty shell with no working engine — the worst possible hackathon outcome.

| | |
|---|---|
| **Prevention** | Design system built once in P4 and then frozen · 15-minute time-box per component · tokens make consistency cheap and drift impossible |
| **Recovery** | Stop all visual work. The token system already guarantees a coherent look without further effort. |

### R8 · Team describes simulated data as live
**Owner:** product-steward
**Impact:** Credibility loss with judges — and it is unrecoverable if they notice before we say it.

| | |
|---|---|
| **Prevention** | Honesty rule in `CLAUDE.md` · the source badge is served by the API, not hardcoded in the client · the demo script contains the exact sentence to say, rehearsed |
| **Recovery** | Correct it immediately and openly. Judges respect *"this is a simulated workspace behind a real connector interface, and here is the interface"* far more than a hedge. Say it **before** they ask. |

---

## Medium — these are recoverable

### R9 · Google SDK surface changes again
**Owner:** runtime-engineer
**Impact:** Provider layer breaks on `uv sync`.
**Note:** Already observed — Google's docs currently disagree with themselves about model IDs and the call surface.

| | |
|---|---|
| **Prevention** | Pin `google-genai` in `pyproject.toml` · exactly one file imports it · startup probe reports what is actually reachable |
| **Recovery** | Fix one file. The blast radius of an SDK change is `providers/gemini.py` and nothing else. |

### R10 · Schema change needed mid-build
**Owner:** system-architect
**Impact:** Migration churn, broken types, lost hours.

| | |
|---|---|
| **Prevention** | Schema frozen and transcribed **completely** in P1 · `verify.py` rule 11 fails on a second migration |
| **Recovery** | Drop and re-baseline deliberately. Never accumulate half-tested migrations under time pressure. |

### R11 · Frontend/backend contract drift
**Owner:** system-architect
**Impact:** Integration failures discovered late.

| | |
|---|---|
| **Prevention** | Types generated from OpenAPI · `verify.py` rule 10 fails on hand-edits to `types/api.ts` |
| **Recovery** | Regenerate. The mismatch surfaces as a TypeScript error, not a runtime bug. |

### R12 · SSE connection drops mid-run
**Owner:** interface-engineer
**Impact:** The UI appears frozen.

| | |
|---|---|
| **Prevention** | 15 s heartbeats · `?from_seq=` replay on reconnect · the stream is explicitly not the source of truth |
| **Recovery** | Automatic fallback to polling `GET /runs/{id}`. The user sees a slightly less smooth narration and nothing else. |

### R13 · Prompt injection from workspace content
**Owner:** system-architect
**Impact:** Reputational if demonstrated by a judge; low practical risk given four defence layers.

| | |
|---|---|
| **Prevention** | Delimited content blocks · schema-constrained output · connector capability allow-list · human approval showing every recipient |
| **Recovery** | None needed — the layered defence is a *strength* to demonstrate. Consider planting an injection attempt in the fixtures and showing it being neutralised, if time permits. |

---

## Low — noted, accepted

| # | Risk | Owner | Handling |
|---|---|---|---|
| R14 | SQLite write contention | platform-engineer | WAL mode; single-user workload makes this theoretical |
| R15 | Bundle size | interface-engineer | Route-level splitting; measured once in P10 |
| R16 | Fixture dates drift stale | runtime-engineer | All dates generated relative to today at seed time |
| R17 | Demo laptop sleeps / notifications appear | assurance-engineer | Pre-demo checklist: DND on, sleep off, one browser window, zoom preset |

---

## Pre-demo checklist

Run this 15 minutes before presenting. Every item, every time.

- [ ] `.env` has ≥ 3 working keys; `/system/providers` shows all healthy
- [ ] Database reseeded to a clean state
- [ ] One full run performed to warm caches and confirm the path
- [ ] Golden-run replay fixture present and tested
- [ ] Wi-Fi tested; replay mode verified with Wi-Fi off
- [ ] Do Not Disturb on; sleep disabled; notifications off
- [ ] Browser zoom set; one window; no other tabs
- [ ] Demo account signed in and ready at the Workspace
- [ ] The exact sentence about the simulated workspace rehearsed
- [ ] Timer confirms the run is under four minutes
