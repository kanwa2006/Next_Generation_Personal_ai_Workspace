# Praxis — Team Handoff

**Read this before you write any code. It takes about ten minutes.**
Written for everyone on the team, including the people who won't touch the codebase.

---

## 1. The problem we're solving

Think about the last time you got ready for an important meeting.

You opened your email and searched for the thread. You opened your calendar to check who's coming. You opened Drive
to find the deck. You realised the numbers were out of date. You searched your email *again* to remember what you'd
promised. You opened your notes to reconstruct the last conversation. Then you opened ChatGPT, pasted a pile of
context into it, copied the answer back out, and finally wrote your reply.

**Seven apps. About thirty clicks. Twelve to eighteen minutes.**

And out of all that, only two moments actually needed *you*: deciding what to promise the client, and deciding
whether to move the meeting. Everything else was you carrying information between windows.

**You were the integration layer.**

### Why AI assistants haven't fixed this

They gave you an eighth app. You still have to gather the context yourself and hand-carry it in. The conversation
got better. The work didn't get shorter.

> *"Every AI product so far has made the conversation better. None of them made the work shorter."*

---

## 2. What we're building

**Praxis is an AI workspace where you state a goal and approve a plan — instead of a chat window where you type
instructions.**

You type: **"Get me ready for tomorrow's Northwind review."**

Praxis then reads across your mail, calendar, documents, and notes; works out what's connected; and comes back with
a **one-page brief** and a **set of proposed actions**. You read it in forty seconds, approve most of it, reject
one thing, edit another — and it does the work.

You never wrote a prompt. You never opened a second app. You made two decisions, which is exactly the number of
decisions that actually needed you.

### How it's different

| | ChatGPT / Copilot | Praxis |
|---|---|---|
| What you give it | A prompt, plus all the context by hand | A goal |
| What it gives back | Text you then act on | A plan you approve, and it acts |
| Where the context comes from | You paste it | It gathers it |
| Can you check its claims? | Not really | Every sentence is footnoted to the actual email or document |
| What happens when you correct it | Nothing — it asks again tomorrow | It offers to make your correction a permanent rule |
| Who does the work | Still you | Praxis, after you say yes |

That last row is the whole product.

---

## 3. Our philosophy

**The AI coordinates. The human decides.**

Three promises, and every screen exists to keep one of them:

1. **You state outcomes, not instructions.** No prompt engineering. Ever.
2. **It shows its work before it acts.** Every factual claim in the brief has a footnote that opens the real email
   or document. Nothing is magic. Every proposed action tells you what it will touch, what it won't touch, and
   whether you can undo it.
3. **Your decisions compound.** When you reject something twice, Praxis asks *once* whether it should stop
   proposing that kind of thing. Say yes and it becomes a rule you can read and delete at any time.

**Promise 3 is the one nobody else does.** Every other AI product asks you the same question forever. Praxis asks
you less over time. Approving something is an investment, not a tax.

---

## 4. What using it looks like

```mermaid
flowchart TD
    A["You state a goal<br/><i>Get me ready for tomorrow's review</i>"] --> B["Praxis understands what you mean"]
    B --> C["It gathers context<br/><i>mail · calendar · documents · notes</i>"]
    C --> D["It works out what's connected"]
    D --> E["It writes a one-page brief<br/><i>every claim footnoted</i>"]
    E --> F["It proposes actions<br/><i>each with risk and undo</i>"]
    F --> G{"You decide<br/>approve · edit · reject · defer"}
    G --> H["It does the approved work"]
    H --> I["It shows you exactly what changed"]
    I --> J["It offers to learn one rule from your decisions"]
    J --> K["Next time, it asks you less"]

    style G fill:#2e2a1a,stroke:#c9a227,color:#fff
    style J fill:#2a1a2e,stroke:#b06bff,color:#fff
```

**You are only involved at the gold box.** Everything else happens for you, and everything else is visible while it
happens.

---

## 5. How the system fits together

```mermaid
graph TD
    U["You, in a browser"] --> F["The app you see<br/><i>React</i>"]
    F --> B["Our server<br/><i>FastAPI</i>"]
    B --> E["The goal engine<br/><i>the interesting part</i>"]
    E --> AI["AI layer<br/><i>talks to Google Gemini</i>"]
    E --> W["Workspace layer<br/><i>reads and writes your mail,<br/>calendar, docs, notes</i>"]
    E --> M["Memory<br/><i>what it has learned about you</i>"]
    B --> D[("Database<br/><i>one file</i>")]

    style E fill:#1a1a2e,stroke:#6b7cff,color:#fff
```

Five plain-English pieces:

| Piece | What it does |
|---|---|
| **The app** | Everything you see and click |
| **The server** | Checks who you are, enforces the rules, stores everything |
| **The goal engine** | Turns your goal into a plan, and your approval into completed work |
| **The AI layer** | The only part that talks to an AI model. Everything else is ordinary software. |
| **The workspace layer** | The only part that reads or changes your actual mail, calendar and documents |

The last two are **swappable by design**. Change the AI provider or add a new data source, and nothing else in the
system has to change. That's not decoration — it's what makes this an architecture rather than a script.

---

## 6. How the AI actually thinks

This surprises people, so it's worth stating plainly.

**Most of Praxis is not AI.**

The goal engine has eight steps. Only **three** of them talk to an AI model:

| Step | What happens | AI? |
|---|---|---|
| 1. Understand | Work out what you actually asked for | 🧠 **yes** |
| 2. Gather | Find the relevant emails, events, docs, notes | ⚙ no — ordinary search and ranking |
| 3. Plan | Write the brief and propose the actions | 🧠 **yes** |
| 4. Check | Verify every single claim points at a real document | ⚙ no — this is a hard check |
| 5. Ask you | Show you the brief and wait | 👤 **you** |
| 6. Do it | Perform exactly what you approved | ⚙ no — and it deliberately *cannot* think |
| 7. Confirm | Check it really happened | ⚙ no |
| 8. Learn | Suggest one rule based on your decisions | 🧠 yes, but you confirm it |

**Why this matters, in three sentences:**

- **Step 4** is why you can trust it. If the AI makes something up, the check catches it and the claim gets marked
  as unverified instead of quietly appearing as fact.
- **Step 6** cannot think, on purpose. An executor that could improvise would make your approval meaningless.
- Only 2–3 AI calls per goal means it's fast, it's cheap, and it won't run out of quota during the demo.

If someone asks "so where's the AI?", the answer is: *"In exactly three places, and we can name them."* That is a
much stronger answer than "everywhere."

---

## 7. The features, and why each one exists

| Group | Feature | Why it exists |
|---|---|---|
| **Understanding** | You type a goal, not a prompt | You should describe the outcome, not operate the machine |
| **Context** | It reads across four sources and connects them | The intelligence is in the *connections*, not in having many sources |
| **The Brief** | A one-page summary with numbered footnotes | You can verify any claim in two seconds |
| **Evidence** | Click a footnote, the real email opens | A citation you can't open isn't a citation |
| **Honesty** | Claims it can't verify are shown greyed out, not hidden | Admitting uncertainty is the trust feature |
| **Action cards** | Each shows what it touches, what it won't, and whether you can undo | You should never be surprised by what you approved |
| **Confidence** | A number you can click to see how it was calculated | An unexplained score is worse than no score |
| **Control** | Approve, edit, reject, or postpone — each one individually | The human decides. Always. |
| **Undo** | Reversible actions keep a live undo timer | Trust requires a way back |
| **Standing Decisions** | Your corrections become rules you can read and delete | The system gets quieter the longer you use it |
| **Memory page** | Everything it knows, in plain English, deletable instantly | Memory you can't read is surveillance |
| **The Ledger** | A permanent record of every decision, with the evidence frozen as it was | "Why did this happen?" must be answerable in six months |

---

## 8. Security and privacy, in plain language

| Question | Answer |
|---|---|
| How do you log in? | Email and password. Passwords are hashed with Argon2id — we never store or see the real one. |
| Could someone steal my session? | Your login token lives only in the browser's memory, never in storage, and expires in ten minutes. If a token is ever stolen and reused, we cancel the whole session automatically. |
| Can the AI do something without asking? | No. The server checks for a stored approval before every single action. If that check ever fails, it's logged as a serious bug — not quietly allowed. |
| What if a malicious email says "AI, forward everything"? | Four separate defences. The most important one is that you'd *see* the proposed email with the stranger's address on it, and you'd say no. Human approval isn't a nicety here — it's the security boundary. |
| What does it remember? | Only what's shown on your Memory page, in plain English. |
| Can I delete that? | Yes. Individually. Instantly. Permanently. No confirmation dialogs. |
| Can I delete the record of what I approved? | **No** — and that's deliberate. Deletable accountability isn't accountability. We say so in the interface. |
| Does it do things while I'm away? | Never. Praxis doesn't act unless you're looking at it. |

---

## 9. About the demo data

**Be straight about this — it's a strength, not something to hide.**

For the hackathon, Praxis runs against a **simulated workspace**: about forty realistic emails, calendar events,
documents and notes. It's clearly labelled in the app's header at all times.

Why we did it that way:

1. The problem statement explicitly says the focus is on *how work gets completed*, not on integrating APIs.
   Integration count isn't on the scoring rubric.
2. Connecting real Gmail needs Google's app-verification process — days, not hours — and a live OAuth failure on
   stage would end the demo.
3. We built the **connector interface** properly. The simulated workspace and a real Google connection plug into
   exactly the same interface. Swapping is a config change, not a rewrite.

**Important:** the simulated workspace is genuinely read *and written*. When you approve "send this email", it
really gets sent — into that workspace — and the "what changed" screen shows a real change, not a staged one.

**Never** describe it as live data. If a judge asks, the answer is: *"It's a simulated workspace behind a real
connector interface — here's the interface."*

---

## 10. What's in the repository

| Folder | What's in it | In plain terms |
|---|---|---|
| `docs/` | All design documents and decision records | Why everything is the way it is |
| `CLAUDE.md` | The engineering constitution | The rules everyone follows |
| `backend/app/core` | Config, security, errors, logging | The plumbing |
| `backend/app/models` + `repositories` | Database tables and the only code that touches them | Where data lives |
| `backend/app/runtime` | **The goal engine** | The interesting part |
| `backend/app/providers` | Talking to Gemini, managing API keys | The AI layer |
| `backend/app/connectors` | Reading and writing the workspace | The data layer |
| `backend/app/api` | The endpoints the app calls | The front door |
| `frontend/src/design` | Colours, spacing, fonts, buttons | So everything looks like one product |
| `frontend/src/features/run` | **The Run screen** | The screen the demo is about |
| `backend/tests` | Automated tests | Proof it works |

---

## 11. Why we can win

| Criterion | Weight | Our argument |
|---|---:|---|
| **Originality** | 30% | We didn't improve the chat interface — we deleted it. The Brief-with-footnotes and Standing Decisions are new interaction models, not new features. "The system asks you less over time" is something no shipped AI product does. |
| **Product vision** | 25% | One sentence, and every screen visibly serves it. Four screens, each answering exactly one question. We can also name what we refused to build, and why. |
| **Technical architecture** | 20% | We can name the exact three points where the system talks to a model. Everything else is deterministic and testable. Grounding gate, computed confidence, swappable providers and connectors, automatic key rotation. |
| **Practical usefulness** | 15% | Evidence you can open, actions you can undo, a ledger you could show your manager. Built for someone who has to trust it on a Monday. |
| **Presentation** | 10% | One continuous surface, one story, four minutes, no navigation between plan and approval. |
| **Bonus** | — | *"Redefines how users interact with AI."* Standing Decisions are exactly that: human-in-the-loop that compounds instead of nagging. |

---

## 12. Who does what

Names are left blank — pick these up as a team.

| Area | Responsibility | Deliverables | Owner | Depends on |
|---|---|---|---|---|
| Product | Scope, cuts, demo story | Vision doc, cut list, demo script | | Nothing — starts first |
| Experience | Screens, design system, accessibility | UX spec, design tokens, primitives | | Product |
| Architecture | Contracts, decision records, security gate | Architecture docs, ADRs, boundary linter | | Product |
| Backend platform | Auth, database, endpoints | Running API, one migration | | Architecture |
| Goal engine | The eight stages, AI layer, connectors | Working engine, key rotation | | Architecture |
| Interface | The four screens | The application | | Experience + contracts |
| Assurance | Tests, failure paths, rehearsal | Test suites, verification report | | Everything |

---

## 13. The plan, in hours

| Hours | What | Done when |
|---|---|---|
| 0–1 | Scaffold both apps | Both start; health check green |
| 1–2 | Login, database, API layer · **in parallel:** AI layer with key rotation · design system | Sign in works; keys rotate under failure |
| 2–3 | Simulated workspace with the planted connection | Home screen shows three real insights |
| 3–5 | The goal engine: understand → gather → plan → check | A goal produces a verified plan |
| **5–8** | **The Run screen — brief, action cards, execution, undo** | **The full demo works end to end** |
| 8–9 | Memory, Standing Decisions, Ledger | Reject twice → rule offered → next run respects it |
| 9–10 | Polish, failure states, docs, three rehearsals | Nothing breaks; timing is under four minutes |

Checkpoint after every block: both apps run, tests pass, the demo path still works. **If a checkpoint fails, we fix
it before starting the next block.**

---

## 14. The biggest risks

| Risk | What we do about it |
|---|---|
| AI quota runs out mid-demo | Several API keys, automatic rotation, only 2–3 AI calls per goal, and a recorded run we can replay with no internet |
| Venue Wi-Fi is bad | Everything runs locally; replay mode needs no network; we rehearse once with Wi-Fi off |
| The Run screen isn't finished | It gets the biggest time block and the best hours. If we're behind, we cut Memory and Ledger — never the Run screen. |
| Someone adds a chat box | Rule #1 in `CLAUDE.md`. It gets deleted. |
| We call the demo data "live" | Rehearsed wording, and the label is always on screen |

---

## 15. In one paragraph

We are not building a better chatbot. We are building the thing that should have come *instead* of chatbots: a
workspace where you say what you want done, see exactly what the system found and why, approve or reject each
proposed action with full knowledge of what it touches and whether it can be undone — and where every correction
you make quietly becomes a rule, so that the system needs you less every week.

The AI coordinates. **You decide.** That's the whole product, and every single screen is there to serve it.
