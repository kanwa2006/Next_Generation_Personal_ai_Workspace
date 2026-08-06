# ADR-005 — Structured memory and Standing Decisions, not RAG

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Runtime Engineer
**This ADR contains the product's primary differentiator.**

## Context
The system must remember projects, preferences, contacts, communication style, and recent decisions — without
becoming intrusive. The obvious 2026 reflex is a vector store.

## Decision
Two structures, both relational, both fully visible to the user.

**1. `memories`** — `kind` (project / contact / preference / style / fact), a machine-readable `payload`, and a
**`statement` in plain English that is shown to the user verbatim**. Retrieval is by kind, key, and recency. No
embeddings, no similarity search.

**2. `standing_decisions`** — the differentiator. When the user gives the **same verdict on the same action kind
twice**, the system offers, once, to make it a permanent rule:

> *"You've declined evening calendar changes twice. Stop proposing calendar changes after 18:00?"*
> **[ Make it a rule ] [ Just this once ]**

Accepted rules are enforced by the deterministic GROUND stage, appear as editable sentences in `/memory`, and are
revocable instantly and permanently.

Each rule stores **both** a `statement` (what the user read and consented to) and a machine-evaluable `condition` +
`effect`. If the two ever disagree, the sentence is the contract and the predicate is the bug.

Pattern detection is **deterministic**, over the ledger. The model is used only to phrase the rule in English.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Vector DB / RAG over workspace + memory | Infrastructure, embedding latency, and opacity to solve a problem we do not have. Our corpus is ~40 items with rich structure. Critically: **a vector store is not auditable**, and auditability *is* the product. A user cannot read, verify, or delete an embedding. |
| Full conversation history as memory | This is a chatbot pattern. There is no conversation to store. |
| Model-decided memory ("remember what seems important") | The exact behaviour that makes AI memory feel invasive. Detection must be deterministic and consent must be explicit. |
| Silent preference learning, no confirmation | Faster, and destroys trust the first time the user notices behaviour they never agreed to. |
| Standing decisions as free text | Not enforceable. The predicate is what makes the rule real rather than decorative. |
| Ask after **one** rejection | Too eager — a single rejection is often situational, not a policy. Two is the threshold where a pattern is credible. |

## Trade-offs
- **Gain:** every memory is a readable sentence the user can verify and delete. Privacy becomes demonstrable rather
  than promised.
- **Gain:** retrieval is a SQL query — microseconds, no external service, no cold start.
- **Gain:** Standing Decisions make human-in-the-loop **compound**. Every other AI product asks the same question
  forever; this one asks less over time. This is the strongest originality argument we have.
- **Cost:** no semantic recall of loosely-worded past facts. Acceptable — the entity graph covers the relationship
  cases that matter, and a hackathon corpus does not need semantic search.
- **Cost:** rule conditions are limited to what the predicate language expresses. Deliberate: a rule the system
  cannot enforce exactly is a rule the user was misled about.

## Consequences
- At most **one** Standing Decision offer per run. Two would make the product feel needy.
- Declining an offer records nothing and suppresses that pattern for the session.
- When a rule suppresses an action, the Brief **says so** — the user must be able to see their own policy working.
- `DELETE /memory/{id}` and `DELETE /memory/standing-decisions/{id}` are hard, immediate, and unconfirmed. Memory the
  user cannot delete is surveillance.
- The ledger is deliberately **not** deletable. That asymmetry is stated in the UI: deletable accountability is not
  accountability.

## Future
If semantic recall is ever needed, `memories.payload` can carry an embedding without changing the interface. Team-
level shared Standing Decisions — a team's approval policy as a real artifact rather than tribal knowledge — is the
most valuable next feature.
