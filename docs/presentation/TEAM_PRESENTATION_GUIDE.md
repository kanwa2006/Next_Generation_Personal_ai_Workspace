# Team Praxis — Presentation Guide

**Read this first.** It's the map for all five member scripts. Each member's own file (`MEMBER_1_KANWA.md` … `MEMBER_5_SURAVI.md`) is self-contained, but this document is what makes the five of you sound like one team instead of five people reading five separate essays.

**Audience:** Hackathon judges, faculty, students.
**Total time:** ~7 minutes presentation + Q&A. One continuous demo, one browser tab, five voices.
**Source of truth for every claim in every script:** the actual repository — `CLAUDE.md`, `docs/`, `docs/adr/`, `backend/`, `frontend/`, `docs/submission/`. Nothing here is invented.

---

## 1. The one thing to internalize before anything else

> **Praxis is an AI workspace where you state a goal and approve a plan — instead of a chat window where you type instructions.**

Every member's script returns to this sentence. If you forget your lines, say this sentence and continue — it is never wrong.

---

## 2. Running order and timing budget

| Order | Member | Segment | Target time | What's happening on screen |
|---|---|---|---|---|
| 1 | **Kanwa Munipalle** | Opening, problem, vision, architecture | 90s | Static — no app open yet, or the sign-in screen |
| 2 | **Sree Hasini** | Login → Workspace → Goal submission | 80s | Live app: sign-in, Workspace home, Attention cards, goal bar submit |
| 3 | **Sajida Khatun** | Runtime lifecycle, backend, security | 90s | Live app: the Run page **orchestrating** — narration lines and evidence chips appearing in real time |
| 4 | **Bhavesh** | Approval, execution, undo, trust, testing | 90s | Live app: the Brief + Action Deck, decisions, Execute, Undo, `/ledger` |
| 5 | **Suravi Sehgal** | Business value, originality, roadmap, close | 60s | Live app or a static closing screen |

**Total: ~6.5–7 minutes**, leaving 3+ minutes for judge Q&A in a typical 10-minute slot.

This is not five separate speeches stitched together — it is **one continuous product demo run once, live**, with the microphone changing hands at natural pauses. Member 2 starts the run. Members 3 and 4 narrate what that *same run* does next. Nobody re-explains what the previous speaker already said.

---

## 3. Before you walk in — the pre-demo checklist

Read this whether or not it's "your" section. If the demo breaks, it breaks for the whole team, not just one presenter.

- [ ] Backend running: `cd backend && .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
- [ ] Frontend running: `cd frontend && pnpm dev`
- [ ] Confirm real provider health, not degraded: `Invoke-RestMethod http://127.0.0.1:8000/api/v1/system/health` → must show `"provider":"ok"`. If it says `"degraded"`, the Gemini keys in `backend\.env` aren't reachable — fix this before presenting, or the Brief will fall back to the honest-but-plainer degraded mode instead of a full generated plan.
- [ ] One test account signed in and ready, sitting on the Workspace screen
- [ ] One full practice run completed within the last hour, so nothing is being demoed cold
- [ ] Browser zoom set so text is readable from the back of the room; one window, no other tabs
- [ ] Do Not Disturb on; notifications off

**The exact goal to submit live:** type or click the Attention-card version of

> *"Get me ready for tomorrow's Northwind review"*

This goal is guaranteed to work well because it targets the seeded demo workspace's planted storyline: an unfulfilled pricing commitment to a client named Ravi Menon, a pricing document that was never shared, and a review meeting tomorrow that depends on both. The model reliably proposes two strong actions here: sending the pricing sheet, and creating a prep note — both reversible, both demonstrable end to end.

---

## 4. Handoff lines — memorize these, not just your own section

A clean handoff is worth more to judges than any single fact. Here is the exact chain:

- **Kanwa → Sree Hasini:** *"Let's stop talking about it and show you. Sree Hasini, take us into the workspace."*
- **Sree Hasini → Sajida:** *"That goal is now running. While it works, Sajida will walk you through what's actually happening under the hood."*
- **Sajida → Bhavesh:** *"So that's the plan Praxis built — and built honestly. Now the moment that matters most: what happens when a human has to decide. Bhavesh."*
- **Bhavesh → Suravi:** *"That's the loop — propose, decide, execute, remember. Suravi will close us out on why that loop matters."*

If the app is slower than expected on the day (cold network, judge Wi-Fi), the next presenter should still take the mic **on cue**, not wait for a specific screen state. Talk over a slow load; never stand in silence.

---

## 5. What not to say — team-wide rules

- **Never say "chatbot."** Praxis is explicitly not one — rule #1 of the entire engineering constitution. If a judge calls it a chatbot, gently correct: *"Actually the opposite — there's no chat box in this product at all."*
- **Never claim the workspace data is live Gmail/Calendar.** It's a deliberately simulated workspace behind a real connector interface (`WorkspaceConnector`), so the demo can't fail on OAuth mid-pitch, and because the problem statement scores *how work gets done*, not API integration count. Say this plainly if asked — see `JUDGE_QA.md`. Never let a judge "discover" it.
- **Never say a number you haven't verified.** Test count is 40 (backend). Don't round it up for effect.
- **Never bad-mouth another teammate's part** or say "I don't know, ask them" without following up yourself first — read `DEMO_USER_WORKFLOW.md` so you can cover for each other.
- **Don't over-promise the roadmap** as if it's built. Suravi's future-scope section is explicitly future — say "next" or "planned," never "it already does."

---

## 6. Technical depth — how deep each person should go

| Depth level | When to use it | Example |
|---|---|---|
| **Plain English** | Always, for the first sentence of any new idea | "It doesn't just chat with you — it plans, then asks you to approve, then does the work." |
| **Product terms** | Second sentence, naming the feature | "We call this the Action Deck." |
| **Technical terms** | Only when a judge asks a technical follow-up, or when it's your named subsystem | "Reversibility comes from the connector's capability manifest, never from the model — that's deliberate." |

Nobody should read a code snippet aloud. If a judge wants to see code, open the file — don't recite it.

---

## 7. Files in this folder

| File | Use it for |
|---|---|
| `MEMBER_1_KANWA.md` … `MEMBER_5_SURAVI.md` | Your individual full script |
| `DEMO_USER_WORKFLOW.md` | The complete 19-step walkthrough everyone should read once, regardless of role |
| `DEMO_TEST_CASES.md` | Practical run-throughs to rehearse before the real presentation |
| `JUDGE_QA.md` | Shared question bank — read the whole thing, not just your subsystem's questions |

Rehearse the full 7 minutes together at least twice before presenting. The individual scripts work; the handoffs are what need practice.
