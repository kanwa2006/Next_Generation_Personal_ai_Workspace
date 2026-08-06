# Judge Q&A — Shared Question Bank

**Read this whole document, not just your subsystem's questions.** Judges don't ask questions in role order — they ask whoever's standing closest, or whoever they made eye contact with. Any of the five of you should be able to give a reasonable answer to any question here; only the *deepest* follow-up needs to route to the actual subsystem owner.

Every answer below is grounded in the actual implementation — nothing is invented for effect.

---

## Category 1 — "Is this just a chatbot with extra steps?"

**Q: What actually makes this different from ChatGPT or Copilot?**
> A: They improve the conversation. We removed it. There's no chat box anywhere in this product — the interaction is goal → brief → decision → execution, and that's a deliberate, hard architectural rule, not a missing feature.

**Q: Isn't "AI workspace" just marketing for a wrapper around an API call?**
> A: The runtime has eight stages. Only three call a model — Interpret, Plan, and Learn. The other five are deterministic code with dedicated automated tests. We can point at the exact three places this system reasons, and nowhere else. That's a much stronger architecture claim than "powered by AI."

**Q: What happens if I just want to chat with it, like a normal assistant?**
> A: You can't, and that's intentional. You state a goal; you don't have a conversation. That constraint is what makes the trust model possible — every action still traces back to a specific approved decision, not an open-ended exchange.

---

## Category 2 — Trust, safety, and hallucination

**Q: How do you stop the AI from making things up?**
> A: Structurally, not by hoping. Every claim in the Brief must cite a real source item that was actually retrieved. A dedicated stage — Ground — checks every citation before the user ever sees it; anything that doesn't resolve gets stripped and the claim renders visibly `unverified`, never silently deleted, never silently presented as fact.

**Q: What if the AI proposes something dangerous or wrong?**
> A: Nothing executes without a human approval decision, recorded in the database, re-checked at execution time — even if you skip the UI entirely and call the API directly. We call this the approval violation tripwire, and it's specifically designed to fail loudly rather than silently let something through.

**Q: Can a malicious document in the workspace trick the AI into doing something bad?**
> A: We defend against this on four separate layers: workspace content is passed to the model as clearly-labeled data, never as instructions; the model can only propose action kinds the connector actually supports; the Ground stage validates every proposed action against that same capability list; and finally, a human sees every recipient and every payload before anything executes. Human approval isn't just a UX nicety here — it's the actual security boundary.

**Q: How is "confidence" calculated — is it just the model guessing?**
> A: No — and that's deliberate. A model rating its own certainty is not a measurement. Confidence is computed from real signals: how many independent sources support a claim, how recent they are, what fraction of citations actually resolved, and whether the action conflicts with an existing rule. A plan built on fabricated sources mathematically cannot score as confident.

---

## Category 3 — The simulated workspace (say this proactively, don't wait to be asked)

**Q: Is this connected to real Gmail / real Calendar?**
> A: No — it runs against a deliberately simulated, seeded workspace behind a real connector interface. We made that choice for two reasons: first, Google's OAuth verification for those scopes takes days, and a live authentication failure mid-demo would end the presentation; second, the problem statement explicitly says the focus is on how work gets done, not on API integration count. The connector interface is real and already implemented — swapping in a live Google connector is a configuration change, not a redesign.

**Q: So none of this is "real"?**
> A: The coordination, reasoning, approval, and execution are completely real — when you approve "send this email," it genuinely gets sent within that simulated workspace, and the outcome you see is a real diff, not a staged screenshot. Only the data source itself is a stand-in for Gmail/Calendar, and it's labeled as such in the interface at all times.

---

## Category 4 — Technical depth (route to Sajida or Kanwa if it goes deep)

**Q: Why SQLite instead of a "real" database?**
> A: Single-node, single-writer workload, zero operational overhead — exactly matched to this scope. All database access goes through a repository layer, so switching to Postgres later is a connection-string change, not an application rewrite.

**Q: Why not microservices?**
> A: Nothing about this workload needs independent scaling — one user per session, sub-second internal calls. We kept the two genuine extension points — the AI provider and the data connector — behind clean interfaces instead, so if we ever needed to split them out, that's possible without a redesign.

**Q: How does API key rotation actually work?**
> A: Keys are auto-discovered from environment variables by pattern matching — `GEMINI_API_KEY`, `GEMINI_API_KEY_1`, `_2`, and so on — with no code change or count configured anywhere. Requests round-robin across healthy keys; a failing key enters cooldown with exponential backoff and rejoins automatically once healthy. We validated this against the live Gemini API, not just in unit tests.

**Q: What's your test coverage like?**
> A: Forty automated backend tests, covering the failure paths specifically — token replay attacks, quota exhaustion, hallucinated citations, unapproved execution attempts — plus a boundary linter that mechanically fails the build if core architectural rules are violated.

**Q: Did you actually find real bugs, or is everything perfect?**
> A: We found and fixed several real ones, and we documented them rather than hiding them — including a genuine concurrency bug where a synchronous API call was blocking the entire server, and a logic bug where a sequence of separate approve/reject decisions could incorrectly close a run and strand an already-approved action. Both have regression tests now. We consider finding and fixing these part of demonstrating engineering discipline, not something to be embarrassed about.

---

## Category 5 — Product and business

**Q: Who is this for?**
> A: Professionals who spend real time as the human integration layer between their own apps — founders, team leads, consultants, students juggling coursework and deadlines. Anyone whose day involves reconstructing context across email, calendar, and documents before they can actually decide anything.

**Q: What's your competitive advantage?**
> A: Standing Decisions, specifically. Every other AI product asks you the same question forever. Ours converts a repeated correction into a rule you can read and delete — the system gets quieter the longer you use it. We haven't seen that pattern in a shipped product.

**Q: How would you monetize this?**
> A: As a workspace subscription, similar to Linear or Notion's seat-based pricing — the value compounds with how much of a person's actual workflow it ends up coordinating.

**Q: What would you build next with more time?**
> A: A real Google Workspace connector using the interface that already exists; Standing Decisions shared across a team, so a team's approval policy becomes something visible rather than tribal knowledge; and extending the same eight-stage engine to goal types beyond meeting preparation — the engine itself doesn't know or care what the goal is about.

---

## Category 6 — Process and team

**Q: How did five people avoid stepping on each other's code in a hackathon?**
> A: Strict single-owner file boundaries, defined up front — every directory in the codebase has exactly one owner, documented, with a change-request process for anyone touching someone else's subsystem. It's in our engineering constitution and reflected in our commit history.

**Q: What was the hardest engineering decision?**
> A: Deciding the runtime should be mostly deterministic code with only three narrow points of AI reasoning, instead of a swarm of AI agents. It's the less flashy-sounding choice, but it's what makes the whole system fast, cheap to run, and — most importantly — actually testable.

**Q: What would you do differently if you started over?**
> A: We'd validate against the real provider earlier in the process rather than near the end — several of the bugs we found only surfaced once we stopped testing against a fake model and used the real Gemini API. That's a genuine lesson, not a rehearsed answer.

---

## Rules for answering anything not covered above

1. **If you don't know, say so and redirect** — "That's a great question, let me bring in [name] who owns that part," is always better than guessing.
2. **Never contradict a number another teammate already said.** If unsure, say "roughly" and move on rather than inventing precision.
3. **If a judge finds a real limitation, agree with them.** Credibility goes up, not down, when a team can say "yes, that's a real gap, and here's what we'd do about it" instead of deflecting.
4. **Keep answers under 20 seconds** unless a judge explicitly asks for more depth — Q&A time is shared across the whole team and the whole room.
