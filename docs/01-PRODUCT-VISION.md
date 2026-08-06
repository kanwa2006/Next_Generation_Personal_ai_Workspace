# Product Vision — Praxis

---

## 1. The name

Fifteen candidates were generated and scored on pronounceability, premium feel, memorability, distinctiveness in
software, and freedom from AI buzzwords.

| # | Name | Meaning / association | Verdict |
|---|---|---|---|
| 1 | **Praxis** | The process by which intention becomes action | **Selected** |
| 2 | Bearing | A bearing reduces friction; a bearing gives direction | Runner-up — too generic as a word mark |
| 3 | Atrium | The open space where every floor of a building connects | Strong, but names a place, not an act |
| 4 | Cairn | Trail marker built stone by stone by those who came before | Beautiful memory metaphor; heavy brand collision in India |
| 5 | Meridian | A line of orientation | Overused in fintech |
| 6 | Fathom | To understand deeply; a unit of depth | Good verb, weak as a product noun |
| 7 | Quorum | The threshold at which a decision becomes valid | Implies groups; we are single-player |
| 8 | Tessera | One tile of a mosaic | Hard to spell aloud |
| 9 | Keel | The structural backbone of a ship | Sturdy but cold |
| 10 | Vantage | A position affording a broad view | Reads corporate/insurance |
| 11 | Helm | You steer, it sails | Collides with Kubernetes Helm |
| 12 | Cadence | The rhythm of work | Multiple existing products |
| 13 | Lattice | The structure of connections | Existing HR platform |
| 14 | Consul | An advisor who does not rule | Collides with HashiCorp Consul |
| 15 | Verso | The turned page | Pretty, meaningless here |

**Praxis** wins because the word *is* the thesis. Praxis is the classical term for the point at which theory becomes
practice — thought turning into action. That is precisely the gap this product closes: an AI that produces
conversation is theory; an AI that produces completed, approved work is praxis. It is one word, four letters of
consonant snap, easy to say, and contains no "AI", "flow", "sync", or "mind".

**Pronounced:** PRAK-sis.

---

## 2. The one sentence

> **Praxis is an AI workspace where you state a goal and approve a plan — instead of a chat window where you type
> instructions.**

And the line that opens the presentation:

> *"Every AI product so far has made the conversation better. None of them made the work shorter."*

---

## 3. The problem, stated precisely

Professionals are the integration layer between their applications. Not the decision-makers — the *plumbing*.

A single ordinary task, "get ready for tomorrow's client review," decomposes into:

```
open mail → search thread → open calendar → check who's attending → open drive →
find the deck → realise the pricing sheet is stale → search mail again for what you
promised → open notes → reconstruct last meeting → open an AI assistant → paste
context → copy the answer → return to mail → write the reply → open calendar → block
prep time
```

Seven applications. Roughly thirty interactions. Twelve to eighteen minutes. And **the only two moments in that
sequence that required judgement** were deciding what to promise the client and deciding whether to move the
meeting. Everything else was carrying information between windows.

Existing AI assistants do not fix this. They add an eighth application, and they require you to hand-carry the
context *into* it. The user is still the integration layer — now with one more tab.

---

## 4. The product thesis

**The AI should coordinate. The human should decide.**

Three commitments follow from that, and every screen in Praxis exists to serve one of them:

1. **You state outcomes, not instructions.** "Get me ready for tomorrow's Northwind review" — not a prompt, not a
   command, not a conversation.
2. **The system shows its work before it acts.** A one-page brief, every factual claim footnoted to a real artifact
   you can open. No claim without a citation. No action without a stated risk and a reversibility guarantee.
3. **Your decisions compound.** Every time you reject or edit a proposal, Praxis offers to make it a permanent rule.
   The system asks you *less* over time. Approval is an investment, not a tax.

Commitment 3 is the one nobody else does, and it is where the originality score lives.

---

## 5. What makes this different — the three moves

### Move 1 — The Brief replaces the chat log
The system's output is an **executive brief**: a short narrative with numbered footnotes. Footnote ⁴ is not a
citation style — it is a link that opens the actual email, event, or document in a side drawer. A claim whose
citation does not resolve to a real artifact is stripped by the system before you ever see it, and if it survives
in weakened form it is visibly marked *unverified*.

*Why it matters:* a chat log asks you to trust prose. A brief with resolvable footnotes lets you verify in two
seconds. That is the difference between an assistant and an instrument.

### Move 2 — The Action Deck replaces the confirmation dialog
Proposals arrive as a deck of cards. Each card carries:

| Field | Example |
|---|---|
| Action | Send the revised pricing sheet to Ravi Menon |
| Why | You committed to this on 27 Jul; it was never sent ⁴ ⁷ |
| Blast radius | Touches: 1 email thread, 1 document share. Does not touch: calendar, other recipients |
| Reversibility | Reversible for 30 minutes |
| Confidence | 0.86 — computed, with the formula one click away |

You approve, edit, reject, or defer each card independently, or approve the lot. Nothing executes without a card
being approved. Irreversible actions cannot be bulk-approved — they demand an individual decision.

### Move 3 — Standing Decisions turn corrections into policy
You reject "move the 6:30pm sync." Praxis notices this is the second time and asks **once**:

> *Should I stop proposing calendar changes after 18:00?*
> **[ Make it a rule ]  [ Just this once ]**

Accept, and a Standing Decision is created. It appears in your Memory page as an editable, deletable sentence in
plain English. From then on the Planner is constrained by it, and any plan that brushes against it says so.

*Why it matters:* every other human-in-the-loop system treats your approval as a gate to pass. Praxis treats it as
**training data you can read and edit**. The product gets quieter the longer you use it — which is the opposite of
every AI tool shipped so far.

---

## 6. Primary users

| Persona | Situation | What Praxis removes | Success signal |
|---|---|---|---|
| **Priya — startup founder** | 20 threads/day, 6 meetings, no chief of staff | Reconstructing context before every meeting | Walks into a call already briefed, without having prepared |
| **Arun — engineering team lead** | Owns delivery across 3 workstreams | Chasing commitments made in scattered threads | Nothing promised gets silently dropped |
| **Sana — final-year student** | Capstone, internships, placements, coursework | Deadline archaeology across mail and docs | Never discovers a deadline the day before |
| **Dev — consultant** | 5 clients, each with its own history | Re-loading a client's entire context from scratch | Client-ready in 90 seconds, not 20 minutes |

Primary persona for the demo: **Priya**. She has the most acute pain and the least institutional support.

---

## 7. Before / after

> ⚠️ **These are design targets, not measurements.**
> **Team action before the demo:** perform the manual baseline once with a stopwatch and a click counter, then
> replace this table with real figures. Present it qualitatively rather than quoting unverified numbers.

| | Today | With Praxis (target) |
|---|---|---|
| Applications opened | 7 | 1 |
| User interactions | ~30 | 1 goal + 1 review pass |
| Elapsed time | 12–18 min | < 2 min |
| Time requiring *your attention* | 12–18 min | ~90 s |
| Decisions actually made by you | 2 | 2 |
| Context reconstructed by hand | Every time | Never twice |
| Trace of why it happened | None | Permanent ledger entry |

The last two rows matter more than the time saving. **The number of real decisions does not drop — that is the
point.** What disappears is the coordination work around them.

---

## 8. Feature set, grouped by why it exists

| Group | Feature | Exists because |
|---|---|---|
| **Understanding** | Goal capture (⌘K), structured interpretation | The user should state an outcome, never a prompt |
| **Context** | Deterministic retrieval across mail / calendar / docs / notes, entity graph | Intelligence comes from *relationships between* sources, not from having many sources |
| **Reasoning** | Planner producing objectives, actions, risks, alternatives | The system must think before it proposes |
| **Trust** | Grounding gate, evidence footnotes, computed confidence, blast radius, reversibility badges | Nothing may feel magical; everything must be checkable |
| **Control** | Action Deck: approve / edit / reject / defer, per card or in bulk | The human decides, always |
| **Execution** | Deterministic executor, retries, undo tokens, live status | Execution follows orders; it never re-plans |
| **Memory** | Structured memory + **Standing Decisions**, fully visible and deletable | Memory the user cannot read is surveillance, not assistance |
| **Accountability** | The Ledger — append-only record of every proposal, decision, and outcome, with evidence frozen at decision time | "Why did this happen?" must be answerable in six months |

---

## 9. What we deliberately will not build

- **A chat box.** Not a small one. Not as a fallback. This is a hard rule in `CLAUDE.md`.
- Model pickers, temperature sliders, prompt editors — the user must never see the machinery.
- A vector database. Memory here is small, structured, and must be auditable.
- Multi-user collaboration, mobile apps, notification centres, settings pages.
- Any dashboard whose purpose is to demonstrate that the system did work.
- Autonomous background execution. Praxis never acts while you are not looking.

---

## 10. Demo scenario selection

Three scenarios were designed and scored.

| | A — "Prepare tomorrow's meeting" | B — "Plan my week" | C — "The client escalated" |
|---|---|---|---|
| Originality | Medium — the expected demo | Low — reads as a to-do app | High — shows reasoning under pressure |
| Cross-source reasoning | Good | Weak (calendar-dominant) | Excellent |
| Buildable in 10h | Yes | Yes | Yes |
| Presentation impact | Good | Poor — no narrative tension | Excellent, but needs backstory setup |
| Risk | Low | Low | Medium — more setup time on stage |
| **Score** | 7/10 | 4/10 | 8/10 |

**Selected: A, rebuilt with C's dramatic structure.** The framing is the familiar "prepare tomorrow's meeting," so
judges need no setup — but the plan surfaces something the user did not know:

> **You promised Northwind a revised pricing sheet nine days ago, in a thread you never replied to. The document
> exists. It was never shared. Tomorrow's agenda item depends on it.**

Three artifacts, three applications, one commitment — a connection no human would have made while scanning an inbox,
and one the audience immediately recognises from their own life. That is the moment the product explains itself.

Full script: `docs/12-DEMO-SCRIPT.md`.

---

## 11. The sentence we want a judge to say

> *"This is the first AI product I've seen that gave me less to read, not more."*
