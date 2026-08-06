# Demo Script

**Length:** 3:50 target, 4:00 hard ceiling.
**Presenter:** one person drives; a second watches the clock and is ready to trigger replay mode.
**Rule:** the demo is a story with one turn in it. Do not narrate features. Let the screen do the work.

---

## The shape

```
0:00  The problem            — 35s   they recognise themselves
0:35  The turn               — 20s   one goal, then silence
0:55  Watching it work       — 30s   context accumulating
1:25  The moment ⭐          — 45s   it found something you didn't know
2:10  The decision           — 45s   approve, reject, edit — with evidence
2:55  It happens             — 25s   real execution, real undo
3:20  The idea ⭐            — 25s   Standing Decisions
3:45  The close              — 15s   one sentence
```

Two starred beats. Everything else is setup for them.

---

## 0:00 — The problem (35s)

*Slide: a single line of text. Nothing else.*

> "Think about the last time you got ready for an important meeting.
>
> You opened your email. Then your calendar. Then Drive — and the numbers were stale. Then your email again, to
> remember what you'd promised. Then your notes. Then you pasted all of it into ChatGPT, copied the answer back
> out, and finally wrote the reply.
>
> Seven apps. Thirty clicks. Fifteen minutes.
>
> And in all of that, **two moments actually needed you.** Everything else was you carrying information between
> windows.
>
> AI didn't fix this. It gave you an eighth app.
>
> **Every AI product so far has made the conversation better. None of them made the work shorter.**"

*→ switch to Praxis, already signed in, sitting on the Workspace.*

---

## 0:35 — The turn (20s)

> "This is Praxis. There's no chat box — you'll notice that's the only thing missing."

*Press ⌘K. Type slowly enough to read:*

```
Get me ready for tomorrow's Northwind review
```

*Press Enter. **Then stop talking for three full seconds.***

That silence is the most important direction in this script. The room needs to watch the system start working
without a voice over it.

---

## 0:55 — Watching it work (30s)

*The orchestration narrates itself. Evidence chips appear on the left.*

> "It's not loading. It's telling you what it's doing.
>
> Reading the goal. Gathering context from four sources — mail, calendar, documents, notes. You can see the
> evidence arriving.
>
> And now it's doing something unusual: **checking every claim it's about to make against the actual document it
> came from.** If it can't find the source, the claim doesn't get to be a fact."

*Plan lands. Pause. Let them see the layout.*

> "That's not a chat reply. That's a brief."

---

## 1:25 — The moment ⭐ (45s)

*Point at the Brief. Read the key sentence aloud, slowly.*

> "Here's what it found.
>
> Tomorrow's review has an agenda item called *commercials*. On the 27th of July, you told Ravi you'd send revised
> pricing by the end of that week. Pricing version 3 was created on the 29th — and it has **never been shared with
> anyone outside the team.** You never replied on that thread.
>
> **Three different applications. One promise. Nine days ago. Nobody would have connected those while scanning an
> inbox.**"

*Hover footnote 4 — the supported sentence highlights. Click it — the real email opens in the drawer.*

> "And every sentence there is a footnote. Not a citation style — a link. That's the actual email."

*Close the drawer. Point at the greyed claim.*

> "And this one it couldn't verify, so it says so. It's greyed out. **It didn't hide the thing it wasn't sure
> about** — that's the part I'd want if I were trusting this on a Monday morning."

**This is the beat the demo exists for. Do not rush it. Do not talk over the drawer opening.**

---

## 2:10 — The decision (45s)

*Move to the Action Deck.*

> "Five proposed actions. Look at what each card tells you before you decide.
>
> What it will do. **Why** — footnoted. What it touches: one thread, one document share. What it leaves alone: your
> calendar, everyone else on the thread. Whether you can undo it — this one's reversible for thirty minutes.
>
> And a confidence score you can click."

*Click the confidence number. The formula appears.*

> "Because a number you can't interrogate is worse than no number at all. That's computed — from how many real
> sources back it, how recent they are, and **what fraction of the model's citations actually resolved.** A plan
> built on invented sources mathematically cannot look confident."

*Approve card 1. Approve card 2. Reject card 4 with a reason chip. Edit card 3 — change one line, approve.*

> "Approve. Approve. This one moves a 6:30 evening sync — no. And this one I'll edit first."

*Point at the bottom of the deck.*

> "Notice this one can't be bulk-approved. It's irreversible, so it demands an individual decision. That's enforced
> on the server, not just greyed out in the interface."

---

## 2:55 — It happens (25s)

*Press Execute. Cards transition in place — no navigation.*

> "No new screen. The cards you approved just become the work.
>
> Sent. Shared. Agenda created. And thirty minutes of undo, counting down, on everything reversible."

*Scroll to the what-changed block. Click one item — it opens the real artifact.*

> "And this is the actual email in the actual workspace. Not a mockup of an outcome — the outcome."

*One sentence, unprompted, before anyone asks:*

> "That workspace is simulated for today, behind a real connector interface — swapping in Gmail is a config change,
> not a rewrite."

**Say this yourself. Never let a judge discover it.**

---

## 3:20 — The idea ⭐ (25s)

*The Standing Decision offer slides in.*

> "And here's the part I actually care about.
>
> I rejected an evening calendar change. It's the second time I've done that. So it asks — **once**:"

*Read the card aloud.*

> "*Stop proposing calendar changes after 6pm?*"

*Click **Make it a rule**. Navigate to `/memory`.*

> "Now it's a sentence I can read. And delete, whenever I want.
>
> Every other AI product asks you the same question forever. **This one asks you less over time.** Approving
> something isn't a tax here — it's an investment.
>
> That's what human-in-the-loop should have meant all along."

---

## 3:45 — The close (15s)

*Return to the Workspace. Let the screen sit still.*

> "One goal. Forty seconds of reading. Two decisions — the same two that actually needed me.
>
> The AI coordinated. **I decided.**
>
> That's Praxis."

*Stop. Do not add anything.*

---

## Q&A — prepared answers

**"Is this just a wrapper around Gemini?"**
> No. Two of the eight steps call a model. The other six — retrieval, grounding, approval, execution, verification,
> and pattern detection — are deterministic code we wrote. The interesting engineering is in the six.

**"How do you stop it hallucinating?"**
> Structurally. Every claim carries a source ID, and a deterministic stage checks that the ID exists *and* was
> actually in the retrieved context. Failed citations get stripped and the claim is demoted to unverified and
> rendered greyed. It's a check, not a promise.

**"Why isn't it connected to real Gmail?"**
> Google's verification for restricted scopes takes days, and a live OAuth failure on stage ends a demo. So we built
> the connector interface properly and shipped a simulated workspace behind it — with real reads, real writes, and
> real undo. The problem statement says the focus is how work gets completed, not API integration count.

**"What if the AI is wrong?"**
> Then you see the evidence it used and reject it — which takes one keystroke. And if you reject the same kind of
> thing twice, it stops proposing it. Being wrong is expected; being wrong *invisibly* is what we designed against.

**"Does it work offline / what if quota runs out?"**
> Key rotation across every key in the environment, automatically discovered, with cooldown and recovery. And two to
> three model calls per goal instead of ten to fifteen — which is a direct consequence of only three steps being AI.

**"What's the one thing you'd build next?"**
> The Google connector, using the interface that's already there. Then Standing Decisions shared across a team —
> so a team's approval policy becomes a real artifact instead of tribal knowledge.

**"How is this different from an agent framework?"**
> Agents decide and act. Praxis proposes and waits. That's not a limitation we couldn't overcome — it's the security
> boundary. A malicious email can't make Praxis do anything, because a human sees the recipient list before anything
> is sent.

---

## Presenter notes

| Do | Don't |
|---|---|
| Pause after pressing Enter | Narrate the loading |
| Read the found insight slowly | Rush the ⭐ moments |
| Say "simulated workspace" yourself, once, unprompted | Wait to be asked |
| Let the drawer open in silence | Talk over an animation |
| Use the keyboard where possible | Hunt for a click target on stage |
| End on the Workspace, still | Add a summary slide after the close |

**Failure recovery:** if a run stalls past six seconds, say *"the venue network is being unkind — here's a recorded
run"* and switch to replay mode. Rehearsed, this costs eight seconds and reads as competence. Unrehearsed, it ends
the demo. **Practise the switch.**
