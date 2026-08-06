# Presentation Script — Kanwa Munipalle

**Role:** Team Lead, AI Systems Architect & Backend Lead
**Segment:** Opening → Problem Statement → Product Vision → Architecture → Transition into demo
**Target time:** ~90 seconds
**You open the presentation. Everyone else builds on what you say here, so say it clearly and don't rush.**

---

## Before you speak

**Stand centered, not behind a laptop.** This is the only segment with no live app on screen, so you *are* the screen for 90 seconds. Open with energy but not performance — you're stating a real problem, not selling a gimmick.

**Screen to display:** Nothing yet, or the Praxis sign-in screen sitting quietly in the background. Do not open the workspace yet — that's Sree Hasini's moment.

---

## Speaking script

*(Body language: open posture, make eye contact across the room, not just at the judges' table. Pause after the first line — let it land.)*

> "Think about the last time you got ready for an important meeting.
>
> You opened your email and searched for a thread. You opened your calendar to check who's coming. You opened Drive to find a document — and realized the numbers were out of date. You searched your email *again* to remember what you'd promised. You opened your notes to reconstruct the last conversation. Then you opened an AI assistant, pasted in a pile of context, copied out an answer, and went back to your inbox to write the reply.
>
> Seven applications. About thirty clicks. Twelve to eighteen minutes.
>
> And out of all of that — only two moments actually needed a human. Deciding what to promise the client. Deciding whether to move the meeting. Everything else was you, manually carrying information between windows."

*(Slight pause. Lean in slightly — this is the thesis line.)*

> "Every AI product so far has made the conversation better. None of them made the work shorter.
>
> We built Praxis to fix that. Praxis is an AI workspace where you state a goal — and approve a plan — instead of opening a chat window and typing instructions."

*(Body language: gesture as if closing a chat window, then opening your hands — visual contrast between "typing" and "approving".)*

> "This is not another chatbot. There is no chat box anywhere in this product — that was a deliberate architectural rule from day one. Instead, the system follows one lifecycle, every time: you state a goal, it understands you, gathers context from your workspace, builds a plan, checks its own claims against real evidence, and only then — after *you* approve — does it act. And when you correct it, it remembers, so it needs less from you the next time."

*(Now shift into architecture — still plain English first, one technical layer added.)*

> "Under the hood, this is a modular monolith — one FastAPI backend, one React frontend, one SQLite database. No microservices, because nothing about this workload needs them. The interesting part is the runtime: eight stages, and only **three** of them ever talk to an AI model — Interpret, Plan, and Learn. Everything else — retrieving your context, checking every citation, executing approved actions, recording the outcome — is ordinary, deterministic, testable code. That's not a limitation. That's the whole trust story: we can tell you exactly the three places this system reasons, and nowhere else."

*(Transition line — hand off clearly, look toward Sree Hasini.)*

> "Let's stop talking about it and show you. Sree Hasini, take us into the workspace."

---

## Key points to hit, in order

1. The real, relatable problem (app-switching, context-carrying)
2. The thesis sentence — say it exactly: *"Every AI product so far has made the conversation better. None of them made the work shorter."*
3. What Praxis is, in one sentence
4. "No chat box" — stated as a deliberate choice, not an omission
5. The full lifecycle named once (goal → understand → gather → plan → check → approve → act → remember)
6. Architecture: modular monolith, three AI-calling stages out of eight
7. Clean handoff to Sree Hasini

## What the audience should notice

- You never once said "we used AI to build a chatbot." You said the opposite, on purpose.
- The problem you described is one *they* have personally lived — that's why it lands.
- You named a specific, falsifiable technical claim ("only three of eight stages call a model") instead of a vague one ("it's powered by AI"). Judges remember specific claims.

---

## Possible judge questions (for your segment specifically)

**Q: "Isn't this just a wrapper around an LLM?"**
> A: "No — two of the eight runtime stages call a model. The other six are deterministic code we wrote: retrieval and ranking, citation verification, confidence scoring, approval enforcement, execution, and audit logging. The interesting engineering is in those six, not in the API call."

**Q: "Why not microservices if this is meant to scale?"**
> A: "Because nothing about this workload needs them — single user per session, no independent scaling axis. We designed the two points that *would* need to scale — the AI provider and the data connector — as clean interfaces, so if we ever needed to split them out, that's a config change, not a rewrite."

**Q: "What makes this different from Copilot or a ChatGPT plugin?"**
> A: "Those improve the conversation. We deleted the conversation. You state an outcome, not a prompt, and the system does the coordinating work a human normally does across seven apps."

**Q: "How long did this take to build?"**
> A: "This was built end-to-end for the Syntax to Code hackathon, Problem Statement 5, under a strict engineering constitution the whole team followed — you'll hear pieces of that discipline from each of us as we go."

---

## What to avoid saying

- Don't say "AI-powered" as a selling point on its own — every product says that. Say *what kind* of AI behavior, specifically.
- Don't get pulled into a deep architecture Q&A here — if a judge pushes hard on backend internals, say *"Sajida owns that part of the system and will go deeper in a minute,"* and keep moving.
- Don't rush the opening problem to save time. It's the foundation the other four segments stand on.
