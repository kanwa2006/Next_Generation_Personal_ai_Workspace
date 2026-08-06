<div align="center">

# Praxis

**An AI workspace where you state a goal and approve a plan — instead of a chat window where you type instructions.**

*Syntax to Code Hackathon · Problem Statement 5 · Building the Next Generation Personal AI Workspace*

</div>

---

> Every AI product so far has made the conversation better. None of them made the work shorter.

---

## Status

**Implementation complete — release ready.** The full lifecycle (goal → interpret → retrieve → plan → ground →
approve → execute → verify → learn) runs end to end, backed by 36 passing tests and a clean `scripts/verify.py`.
Validated live in a real browser: goal capture, the Brief with working footnotes, the Action Deck (approve / edit /
reject / defer, bulk-approve excluding irreversible actions), execution, undo, a Standing Decision offer accepted
into `/memory`, and the full trail in `/ledger`.

**Not yet exercised live:** the reasoning path with a real Gemini key — add one to `backend/.env` to move the
Interpret/Plan/Learn stages out of their (fully honest, tested) degraded fallback.

---

## The problem

Getting ready for one meeting means opening mail, then calendar, then Drive, then mail again to remember what you
promised, then notes, then an AI assistant to paste it all into — seven applications, around thirty clicks, fifteen
minutes. Only **two** moments in that sequence needed your judgement. The rest was you carrying information between
windows.

**You are the integration layer.** AI assistants didn't fix that. They gave you an eighth app.

## What Praxis does

You type one thing:

```
Get me ready for tomorrow's Northwind review
```

Praxis reads across your mail, calendar, documents, and notes; works out what is connected; and returns a **one-page
brief** with numbered footnotes that open the actual source, plus a **deck of proposed actions** — each showing what
it touches, what it leaves alone, whether it can be undone, and a confidence score you can click to see how it was
computed.

You approve some, reject one, edit another. It does the work. Then it offers to turn your correction into a
permanent rule — so next time, it asks you less.

**The AI coordinates. You decide.**

---

## Three ideas that make it different

| | |
|---|---|
| **The Brief, not the chat** | Output is an executive brief with resolvable footnotes. A claim whose citation doesn't point at a real artifact is stripped before you see it — and if it survives in weakened form, it renders visibly *unverified*. Hallucination is a UI state, not a risk. |
| **The Action Deck, not a dialog** | Every proposal shows blast radius, reversibility, and computed confidence. Irreversible actions cannot be bulk-approved — enforced on the server, not greyed out in the UI. |
| **Standing Decisions** | Reject the same kind of thing twice and Praxis asks, once, whether it should stop proposing it. Say yes and it becomes an editable sentence you can delete. **Every other AI product asks the same question forever. This one asks less over time.** |

---

## Architecture in one picture

```mermaid
graph LR
    G["Goal"] --> I["INTERPRET 🧠"]
    I --> R["RETRIEVE ⚙"]
    R --> P["PLAN 🧠"]
    P --> GR["GROUND ⚙"]
    GR --> A{"APPROVE 👤"}
    A --> E["EXECUTE ⚙"]
    E --> V["VERIFY ⚙"]
    V --> L["LEARN 🧠→👤"]

    style I fill:#2a1a2e,stroke:#b06bff,color:#fff
    style P fill:#2a1a2e,stroke:#b06bff,color:#fff
    style L fill:#2a1a2e,stroke:#b06bff,color:#fff
    style A fill:#2e2a1a,stroke:#c9a227,color:#fff
```

**Eight stages. Three of them talk to a model.** Retrieval, grounding, approval, execution and verification are
ordinary deterministic code — which is why the system is fast (3–6 s), cheap (2–3 model calls per goal), fully
testable offline, and honest.

The Executor **cannot** make a model call. That is what makes your approval mean something.

**Stack:** React 19 · TypeScript · Vite · Tailwind · shadcn/ui — FastAPI · SQLAlchemy · SQLite · Alembic —
Gemini behind a provider abstraction with automatic key discovery and rotation.

---

## Running it

```bash
cp .env.example backend/.env    # add at least one GEMINI_API_KEY, generate a JWT secret
```

```bash
cd backend && uv sync && alembic upgrade head && uv run uvicorn app.main:app --port 8000
```

If `uv` isn't available, a plain venv works identically:
`python -m venv .venv && .venv/bin/pip install -e ".[dev]" && .venv/bin/alembic upgrade head && .venv/bin/uvicorn app.main:app --port 8000`

```bash
cd frontend && pnpm install && pnpm dev
```

No external services. The database is a file. Adding more API keys means adding lines to `.env` — never a code
change. Without a Gemini key, Praxis still runs — Interpret/Plan degrade honestly to a context-only brief instead
of crashing.

---

## Documentation

Start with **[`docs/11-TEAM-HANDOFF.md`](docs/11-TEAM-HANDOFF.md)** — ten minutes, no jargon, written for everyone.

| Document | |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | **The engineering constitution.** Rules, agent ownership, gates, Definition of Done |
| [00 Architecture Review](docs/00-ARCHITECTURE-REVIEW.md) | Every assumption challenged; eleven corrections; go/no-go |
| [01 Product Vision](docs/01-PRODUCT-VISION.md) | Name, thesis, personas, features, demo selection |
| [02 User Workflow](docs/02-USER-WORKFLOW.md) | The UX specification — screens, states, motion, accessibility |
| [03 System Architecture](docs/03-SYSTEM-ARCHITECTURE.md) | Modules, boundaries, provider and connector layers |
| [04 Runtime Architecture](docs/04-RUNTIME-ARCHITECTURE.md) | The eight stages, in detail |
| [05 Data Model](docs/05-DATA-MODEL.md) | Tables, indexes, retention |
| [06 API Contracts](docs/06-API-CONTRACTS.md) | Frozen before frontend work begins |
| [07 Security Model](docs/07-SECURITY-MODEL.md) | Threat model, auth, prompt injection, Gate S checklist |
| [08 Repository Structure](docs/08-REPOSITORY-STRUCTURE.md) | Every folder justified; rejected folders explained |
| [09 Build Plan](docs/09-BUILD-PLAN.md) | Ten hours, eleven phases, checkpoints, cut order |
| [10 Risk Register](docs/10-RISK-REGISTER.md) | Ranked risks and the pre-demo checklist |
| [11 Team Handoff](docs/11-TEAM-HANDOFF.md) | **Start here** |
| [12 Demo Script](docs/12-DEMO-SCRIPT.md) | Four minutes, beat by beat |
| [ADRs](docs/adr/README.md) | Fourteen decision records, with the alternatives we rejected |

---

## About the demo workspace

Praxis runs against a **simulated workspace** — around forty realistic emails, events, documents and notes — behind
a real `WorkspaceConnector` interface. It is labelled in the app header at all times and is never described as live
data.

This was a deliberate architectural decision, recorded in [ADR-006](docs/adr/ADR-006-workspace-connectors.md).
Google OAuth verification for restricted scopes takes days, a live OAuth failure would end a stage demo, and the
problem statement explicitly says the focus is *how work gets completed*, not API integration count.

The simulated workspace supports **real reads, real writes, and real undo** — approving "send this email" genuinely
changes the workspace, so the what-changed view shows an actual diff. A Google connector implements the same four
methods; nothing else in the system changes.

---

## Judging alignment

| Criterion | Weight | Where it's earned |
|---|---:|---|
| Originality | 30% | Standing Decisions · the Brief with grounded footnotes · no chat box, deliberately |
| Product vision | 25% | One sentence, four screens, an explicit list of what we refused to build |
| Technical architecture | 20% | Named determinism boundary · grounding gate · swappable providers and connectors · automatic key rotation |
| Practical usefulness | 15% | Openable evidence · real undo · a ledger you could show your manager |
| Presentation | 10% | One continuous surface; four-minute story with no navigation between plan and approval |

---

<div align="center">

**The AI coordinates. The human decides.**

</div>
