# SOFTWARE REQUIREMENTS SPECIFICATION
# Praxis — Goal-Driven Personal AI Workspace

**Version 1.0**  
**Date:** 06-08-2026  
**Project Name:** Praxis  
**Hackathon:** Syntax2Code Hackathon (Problem Statement 5)  
**Team Name:** Team Praxis  
**Prepared By:** Team Praxis  
**Document Owner:** Bhavesh (Documentation Engineer)  

---

## Document Revision History

| Version | Date | Description | Author |
|---|---|---|---|
| 0.1 | 05-Aug-2026 | Initial architecture review, thesis definition, and scope freezing | Kanwa Munipalle (AI Architect) |
| 0.5 | 05-Aug-2026 | Data model, frozen API contracts, and user workflow specification | Sajida Khatun & Sree Hasini |
| 0.8 | 06-Aug-2026 | Full 8-stage Goal Engine runtime implementation and test suite verification | Bhavesh & Suravi Sehgal |
| 1.0 | 06-Aug-2026 | Finalized Software Requirements Specification for hackathon submission | Team Praxis |

---

## Table of Contents
1. [Introduction](#1-introduction)  
   1.1 [Purpose](#11-purpose)  
   1.2 [Scope](#12-scope)  
   1.3 [Intended Audience](#13-intended-audience)  
   1.4 [Definitions & Acronyms](#14-definitions--acronyms)  
   1.5 [References](#15-references)  
2. [Project Overview](#2-project-overview)  
   2.1 [Business Background](#21-business-background)  
   2.2 [Existing Problem](#22-existing-problem)  
   2.3 [Why Praxis Is Needed](#23-why-praxis-is-needed)  
   2.4 [Objectives](#24-objectives)  
   2.5 [Expected Benefits](#25-expected-benefits)  
3. [Problem Statement](#3-problem-statement)  
   3.1 [Current Pain Points](#31-current-pain-points)  
   3.2 [Existing Workflow](#32-existing-workflow)  
   3.3 [Challenges](#33-challenges)  
   3.4 [Impact on Users](#34-impact-on-users)  
4. [Proposed Solution](#4-proposed-solution)  
   4.1 [Overall Solution](#41-overall-solution)  
   4.2 [Major Capabilities](#42-major-capabilities)  
   4.3 [High-Level Workflow & 8-Stage Runtime](#43-high-level-workflow--8-stage-runtime)  
5. [User Personas](#5-user-personas)  
6. [Functional Requirements](#6-functional-requirements)  
7. [Non-Functional Requirements](#7-non-functional-requirements)  
8. [User Stories](#8-user-stories)  
9. [System Features](#9-system-features)  
10. [Assumptions](#10-assumptions)  
11. [Constraints](#11-constraints)  
12. [Technology Stack](#12-technology-stack)  
13. [Future Enhancements](#13-future-enhancements)  
14. [Risks](#14-risks)  
15. [Known Limitations](#15-known-limitations)  
16. [Conclusion](#16-conclusion)  

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional and non-functional requirements for **Praxis**, a personal AI workspace built for the Syntax2Code Hackathon (Problem Statement 5). Praxis introduces a paradigm shift in human-AI interaction: replacing chat windows and instruction prompts with a goal-driven operating model where users state an outcome and approve a generated plan.

### 1.2 Scope
This specification covers the full end-to-end Praxis application, including:
- **Authentication & Security:** JWT authentication with memory-stored access tokens, HTTP-only refresh token rotation, and Argon2id password hashing.
- **Workspace Connector Layer:** Multi-source integration across Email, Calendar, Documents, and Notes via a unified `WorkspaceConnector` interface.
- **8-Stage Goal Engine Runtime:** State-machine pipeline (`INTERPRET` → `RETRIEVE` → `PLAN` → `GROUND` → `AWAIT_APPROVAL` → `EXECUTE` → `VERIFY` → `LEARN`).
- **Interactive Surfaces:** Workspace Home, Run Surface (Brief + Action Deck), Memory Surface (Standing Decisions), and Audit Ledger.
- **Provider Layer & Key Pool:** Multi-key discovery, automatic rotation, quota cooldown, and fallback chains.

### 1.3 Intended Audience
This document is prepared for hackathon evaluators, system architects, software engineers, security auditors, and product managers reviewing the Praxis platform.

### 1.4 Definitions & Acronyms

| Term / Acronym | Definition |
|---|---|
| **ADR** | Architectural Decision Record |
| **Action Deck** | The interactive card interface displaying proposed actions with blast radius, reversibility, and computed confidence |
| **Brief** | An executive summary of context and findings with numbered footnotes linking directly to source evidence |
| **Grounding Gate** | A deterministic pipeline stage that verifies every claim against retrieved context and strips unresolvable citations |
| **JWT** | JSON Web Token (used for stateless API authorization) |
| **RunState** | The central immutable data structure tracking the lifecycle of a user goal across all 8 runtime stages |
| **SSE** | Server-Sent Events (used for streaming stage progress to the frontend) |
| **Standing Decision** | A persistent, plain-English policy rule generated from repeated user approval/rejection patterns |

### 1.5 References
1. [`CLAUDE.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/CLAUDE.md) — Praxis Engineering Constitution
2. [`README.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/README.md) — System Overview & Getting Started
3. [`docs/00-ARCHITECTURE-REVIEW.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/00-ARCHITECTURE-REVIEW.md) — Architecture Review & Assumption Challenge
4. [`docs/01-PRODUCT-VISION.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/01-PRODUCT-VISION.md) — Product Vision & Persona Specifications
5. [`docs/02-USER-WORKFLOW.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/02-USER-WORKFLOW.md) — UX & Interaction Design Specification
6. [`docs/03-SYSTEM-ARCHITECTURE.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/03-SYSTEM-ARCHITECTURE.md) — System Architecture & Component Boundaries
7. [`docs/04-RUNTIME-ARCHITECTURE.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/04-RUNTIME-ARCHITECTURE.md) — Runtime Architecture & Goal Engine Pipeline
8. [`docs/05-DATA-MODEL.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/05-DATA-MODEL.md) — Relational Schema & Persistence Specifications
9. [`docs/06-API-CONTRACTS.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/06-API-CONTRACTS.md) — OpenAPI & API Endpoints Specifications
10. [`docs/07-SECURITY-MODEL.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/07-SECURITY-MODEL.md) — Threat Model & Security Checklist
11. [`docs/08-REPOSITORY-STRUCTURE.md`](file:///C:/Users/acer/OneDrive/Desktop/PS5/docs/08-REPOSITORY-STRUCTURE.md) — Codebase Layout & Directory Standards

---

## 2. Project Overview

### 2.1 Business Background
Knowledge workers spend up to 60% of their workday carrying context between disparate applications—checking emails, reviewing calendar events, searching documents, and cross-referencing meeting notes. Existing AI assistants have merely added an additional tab, requiring users to manually copy-paste prompt context.

### 2.2 Existing Problem
The user currently acts as the human "integration layer" between disconnected applications. A simple objective such as "Prepare for tomorrow's meeting" forces a user through ~30 manual clicks across 7 separate applications.

### 2.3 Why Praxis Is Needed
Praxis shifts the core AI paradigm:
- **From Instructions to Goals:** Users state high-level outcomes rather than typing step-by-step prompts.
- **From Black-Box Generation to Verifiable Evidence:** All synthesized claims carry numbered citations linked directly to underlying workspace items.
- **From Repetitive Approvals to Compounding Policy:** Repeated user choices are converted into Standing Decisions, making the system quieter and more autonomous over time.

### 2.4 Objectives
1. Eliminate manual cross-application context gathering.
2. Provide a single-surface execution model where plan creation, approval, and execution occur without screen transitions.
3. Guarantee that no external mutation (sending emails, modifying calendar events, updating documents) occurs without explicit user consent.
4. Establish an append-only Audit Ledger tracking every decision, execution, and evidence snapshot.

### 2.5 Expected Benefits
- Reduces context reconstruction time from 15 minutes to under 90 seconds.
- Guarantees 100% server-side enforcement of user approvals prior to action execution.
- Eliminates hallucinated facts through deterministic citation grounding.

---

## 3. Problem Statement

### 3.1 Current Pain Points
- **Context Fragmentation:** Information is scattered across email threads, calendar invites, cloud documents, and personal notes.
- **Cognitive Load:** Users spend mental effort formatting instructions for AI chatbots instead of making decisions.
- **Lack of Trust:** Generative AI tools hallucinate facts without providing verifiable links to original source materials.
- **No Memory of Preferences:** Conversational AI tools require users to restate rules and constraints in every new chat session.

### 3.2 Existing Workflow
```
Open Mail → Search Thread → Open Calendar → Check Attendees → Open Drive → 
Find Deck → Search Notes → Reconstruct Context → Open Chatbot → Paste Context → 
Copy Answer → Compose Email → Update Calendar
```

### 3.3 Challenges
- Chatbot interfaces require user prompt engineering.
- Autonomous AI agents carry high security risks when executing actions without stored approval records.
- API quota limitations and latency spikes degrade user experience.

### 3.4 Impact on Users
Knowledge workers waste hours daily on routine coordination rather than high-value decision-making.

---

## 4. Proposed Solution

### 4.1 Overall Solution
Praxis is a goal-driven personal AI workspace built on a modular monolith architecture. It combines deterministic data retrieval and verification with narrow, structured LLM reasoning calls.

```
Goal → Interpret → Retrieve → Plan → Ground → Approve → Execute → Verify → Learn
        🧠          ⚙          🧠     ⚙        👤        ⚙         ⚙        🧠→👤
```

### 4.2 Major Capabilities
1. **The Brief:** A concise narrative executive summary with resolvable evidence footnotes.
2. **The Action Deck:** Interactive proposal cards detailing blast radius, reversibility class, and computed confidence scores.
3. **Standing Decisions:** Persistent memory rules automatically offered when repetitive user decision patterns are detected.
4. **The Audit Ledger:** An immutable append-only record of all runs, decisions, executions, and frozen evidence snapshots.
5. **Provider Key Pool:** Multi-key discovery, health tracking, and automatic cooldown management for LLM providers.

### 4.3 High-Level Workflow & 8-Stage Runtime

| Stage | Type | Description |
|---|---|---|
| **INTERPRET** | 🧠 LLM | Converts raw user goal text into a structured goal schema with deliverables and time windows. |
| **RETRIEVE** | ⚙ Deterministic | Fetches relevant workspace items across Mail, Calendar, Docs, and Notes using weighted scoring. |
| **PLAN** | 🧠 LLM | Synthesizes a draft brief with cited claims and proposed action cards. |
| **GROUND** | ⚙ Deterministic | Resolves citations against retrieved items; strips unverified claims; computes confidence scores. |
| **AWAIT_APPROVAL** | 👤 Human | Displays the Brief and Action Deck; captures user decisions (approve, modify, reject, defer). |
| **EXECUTE** | ⚙ Deterministic | Re-verifies server-side approval; executes approved actions via the workspace connector. |
| **VERIFY** | ⚙ Deterministic | Confirms post-execution workspace state and generates undo tokens for reversible actions. |
| **LEARN** | 🧠→👤 Hybrid | Identifies repetitive decision patterns and offers plain-English Standing Decision rules. |

---

## 5. User Personas

| Persona | Role / Situation | Primary Pain Point | Success Metric with Praxis |
|---|---|---|---|
| **Priya** | Startup Founder | Manages 20 threads/day and 6 meetings without executive support | Prepares for client reviews in < 90 seconds without manual prep |
| **Arun** | Engineering Team Lead | Manages delivery across 3 concurrent workstreams | Guarantees zero promised commitments are dropped across email threads |
| **Sana** | Final-Year Student | Balances capstone project, placements, and coursework | Tracks multi-source academic deadlines automatically |
| **Dev** | Consultant | Manages 5 separate client engagements simultaneously | Reconstructs client engagement context instantly |

---

## 6. Functional Requirements

Requirements are directly derived from the implemented repository modules.

### 6.1 Authentication & User Management (AUTH)
- **FR-AUTH-01:** The system shall support user registration via `POST /auth/register` with email, password, and display name.
- **FR-AUTH-02:** The system shall enforce a minimum password length of 10 characters and hash passwords using Argon2id (`argon2-cffi`).
- **FR-AUTH-03:** The system shall authenticate users via `POST /auth/login` and issue a short-lived JWT access token (10 minutes) stored in memory.
- **FR-AUTH-04:** The system shall issue an opaque refresh token in an `HttpOnly; Secure; SameSite=Lax` cookie (`/api/v1/auth`).
- **FR-AUTH-05:** The system shall rotate refresh tokens on every `POST /auth/refresh` request and revoke the entire token family upon detecting token reuse.
- **FR-AUTH-06:** The system shall clear authentication cookies and invalidate active token families upon `POST /auth/logout`.

### 6.2 Workspace Connector & Data Retrieval (WS)
- **FR-WS-01:** The system shall provide a unified `WorkspaceConnector` interface supporting Email, Calendar, Document, and Note entities.
- **FR-WS-02:** The system shall provide a `SimulatedConnector` seeded with realistic multi-source workspace items for reliable demo execution.
- **FR-WS-03:** The system shall serve workspace overview metrics and high-priority attention items via `GET /workspace/summary`.
- **FR-WS-04:** The system shall retrieve full item details and connected entity relationships via `GET /workspace/items/{id}`.
- **FR-WS-05:** The system shall label the active workspace connector in the UI header at all times.

### 6.3 Goal Engine & Runtime Pipeline (ENGINE)
- **FR-ENGINE-01:** The system shall accept goal text input (3–500 characters) via `POST /runs` and initialize an immutable `RunState`.
- **FR-ENGINE-02:** The system shall stream real-time pipeline execution progress via Server-Sent Events (SSE) at `GET /runs/{id}/stream`.
- **FR-ENGINE-03:** The system shall support polling fallback via `GET /runs/{id}` returning complete authoritative `RunState`.
- **FR-ENGINE-04:** The system shall allow users to cancel active runs in `running` or `awaiting_approval` states via `POST /runs/{id}/cancel`.

### 6.4 Planning, Grounding & Citation (GROUND)
- **FR-GROUND-01:** The system shall enforce structured JSON output schemas for all LLM reasoning calls (`INTERPRET`, `PLAN`, `LEARN`).
- **FR-GROUND-02:** The system shall validate that every claim in the generated brief resolves to an existing retrieved context item.
- **FR-GROUND-03:** The system shall demote unresolvable claims to `unverified` status and render them visibly in the UI.
- **FR-GROUND-04:** The system shall compute action confidence deterministically based on source count, recency, citation validity rate, and Standing Decision conflicts.
- **FR-GROUND-05:** The system shall suppress proposed actions that violate active Standing Decisions and display a suppression notification in the brief.

### 6.5 Action Deck Approval & Execution (EXEC)
- **FR-EXEC-01:** The system shall present proposed actions as individual cards detailing blast radius, reversibility class, and confidence scores.
- **FR-EXEC-02:** The system shall capture batch user decisions (`approve`, `modify`, `reject`, `defer`) via `POST /runs/{id}/decisions`.
- **FR-EXEC-03:** The system shall enforce server-side validation during `POST /runs/{id}/execute` to ensure no unapproved action is executed.
- **FR-EXEC-04:** The system shall exclude irreversible actions from bulk approval triggers.
- **FR-EXEC-05:** The system shall issue undo tokens for time-boxed reversible actions (`POST /runs/{id}/actions/{action_id}/undo`).

### 6.6 Memory, Standing Decisions & Audit Ledger (LEDGER)
- **FR-LEDGER-01:** The system shall record plain-English user rules as Standing Decisions in `/memory`.
- **FR-LEDGER-02:** The system shall allow users to view (`GET /memory`) and immediately delete (`DELETE /memory/{id}`) stored memory entries.
- **FR-LEDGER-03:** The system shall detect repeated user decision patterns and generate Standing Decision offers.
- **FR-LEDGER-04:** The system shall maintain an append-only Audit Ledger (`GET /ledger`) recording all run decisions, executions, and frozen evidence snapshots.

### 6.7 Provider Management & Key Pool (PROVIDER)
- **FR-PROVIDER-01:** The system shall discover API keys dynamically from environment variables matching `<PROVIDER>_API_KEY[_n]`.
- **FR-PROVIDER-02:** The system shall rotate keys round-robin and track per-key health status.
- **FR-PROVIDER-03:** The system shall place failing or rate-limited API keys into an automatic cooldown state.
- **FR-PROVIDER-04:** The system shall fall back to context-only degraded briefs if LLM provider services are completely unavailable.

---

## 7. Non-Functional Requirements

### 7.1 Security (NFR-SEC)
- **NFR-SEC-01:** All password storage shall utilize Argon2id password hashing.
- **NFR-SEC-02:** Access tokens shall be stored exclusively in memory and expire after 10 minutes.
- **NFR-SEC-03:** Refresh tokens shall be stored in `HttpOnly; Secure; SameSite=Lax` cookies with automatic family revocation upon reuse detection.
- **NFR-SEC-04:** Every database query shall enforce user isolation by requiring and filtering on `user_id`.
- **NFR-SEC-05:** HTTP security headers (`Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`) shall be enforced on all responses.

### 7.2 Performance & Latency (NFR-PERF)
- **NFR-PERF-01:** `GET /workspace/summary` response time shall be < 80 ms.
- **NFR-PERF-02:** `POST /runs` creation and stream initiation shall be < 300 ms.
- **NFR-PERF-03:** End-to-end pipeline execution from goal submission to `plan.ready` shall complete in 3–6 seconds.

### 7.3 Reliability & Availability (NFR-REL)
- **NFR-REL-01:** The system shall maintain operational capability via degraded fallbacks even when external LLM providers are unreachable.
- **NFR-REL-02:** The system shall support idempotent execution for all run creation and action execution requests using `Idempotency-Key` headers.

### 7.4 Usability & Accessibility (NFR-USE)
- **NFR-USE-01:** The workspace UI shall adhere to a single-surface execution model without forcing screen navigation between plan, approval, and execution.
- **NFR-USE-02:** All interactive components shall support full keyboard navigation and visible focus indicators.

---

## 8. User Stories

| ID | Persona | User Story | Acceptance Criteria |
|---|---|---|---|
| **US-01** | Priya | As a founder, I want to type a single goal so that Praxis synthesizes context from my email, calendar, docs, and notes. | Goal submitted; 8-stage pipeline runs; Brief with evidence footnotes displays within 6 seconds. |
| **US-02** | Priya | As a founder, I want to click evidence footnotes in the Brief so that I can inspect original emails or documents in a side drawer. | Clicking footnote `[1]` opens the evidence drawer with the complete source document text and metadata. |
| **US-03** | Arun | As a team lead, I want to review proposed actions as individual cards so that I can see their blast radius and reversibility before approving. | Cards display affected entities, reversibility badge, and computed confidence; approve/reject buttons work per card. |
| **US-04** | Arun | As a team lead, I want to edit an action's body before approving so that the executed email contains my precise wording. | Selecting 'Modify' allows inline editing; both original and modified payloads are recorded in the Ledger. |
| **US-05** | Sana | As a student, I want to undo an executed action within 30 minutes so that accidental email sends or calendar changes can be reverted. | Clicking 'Undo' on a completed action card reverts the workspace state and updates card status to `undone`. |
| **US-06** | Dev | As a consultant, I want repeated rejections to turn into Standing Decisions so that Praxis stops proposing actions I routinely reject. | Rejecting similar actions twice triggers a Standing Decision offer; accepting adds a plain-English rule to `/memory`. |
| **US-07** | Dev | As a consultant, I want to view and delete stored memory rules at any time so that I maintain complete control over system behavior. | `/memory` page lists active Standing Decisions; clicking 'Delete' permanently removes the rule immediately. |
| **US-08** | Priya | As a founder, I want an immutable Audit Ledger of all actions so that I can review past decisions and evidence snapshots. | `/ledger` displays paginated audit entries detailing goals, actions, decisions, timestamps, and frozen evidence. |

---

## 9. System Features

### 9.1 Workspace Home Surface
- Displays greeting, pending attention items, in-flight runs, and source item counts across Mail, Calendar, Docs, and Notes.
- Provides goal input bar supporting quick goal submission.

### 9.2 Run Execution Surface (`/run/:id`)
- **Left Panel (The Brief):** Displays structured goal summary, narrative executive brief with clickable evidence footnotes, assumptions, risks, and Standing Decision suppression notices.
- **Right Panel (The Action Deck):** Displays action proposal cards with blast radius breakdown, reversibility badges, confidence score popovers, and batch approval controls.

### 9.3 Memory Surface (`/memory`)
- Displays active Standing Decisions and learned user preferences.
- Provides immediate deletion controls for user memory management.

### 9.4 Audit Ledger Surface (`/ledger`)
- Displays append-only audit trail with filtering by verdict and date range.
- Shows frozen evidence snapshots captured at the exact moment of user decision.

---

## 10. Assumptions
1. The backend application runs in a Python 3.12+ environment with SQLite database access.
2. At least one valid LLM API key (or degraded fallback mode) is configured in environment variables.
3. The frontend runs in modern ECMAScript-compliant web browsers supporting Server-Sent Events and ES6 modules.

## 11. Constraints
1. **No Chat Box:** The application strictly enforces a goal → brief → approval → execution workflow without fallback chat interfaces.
2. **Deterministic Execution:** The Executor component is prohibited from making LLM calls; it executes approved actions deterministically.
3. **Single Monolith Repo:** Frontend and backend reside in a unified codebase structure.

---

## 12. Technology Stack

Derived directly from `pyproject.toml`, `package.json`, and `backend/app/core/config.py`.

```
+-----------------------------------------------------------------------+
|                           FRONTEND STACK                              |
| React 19 · TypeScript · Vite · Tailwind CSS · shadcn/ui · Lucide Icons|
+-----------------------------------------------------------------------+
                                   │  HTTP / SSE
                                   ▼
+-----------------------------------------------------------------------+
|                           BACKEND STACK                               |
| FastAPI · Pydantic v2 · SQLAlchemy 2.0 · Alembic · Argon2id · SlowAPI |
+-----------------------------------------------------------------------+
                                   │  SQL / ORM
                                   ▼
+-----------------------------------------------------------------------+
|                         PERSISTENCE LAYER                             |
| SQLite3 (WAL Mode, Foreign Key Constraints Enabled)                  |
+-----------------------------------------------------------------------+
                                   │  Provider Abstraction
                                   ▼
+-----------------------------------------------------------------------+
|                          LLM PROVIDER LAYER                           |
| ProviderManager · KeyPool · Dynamic Model Chains (Fast / Balanced)    |
+-----------------------------------------------------------------------+
```

- **Backend Framework:** FastAPI 0.115+
- **ORM & Database:** SQLAlchemy 2.0+ with SQLite3
- **Data Validation:** Pydantic v2
- **Password Security:** Argon2id (`argon2-cffi`)
- **Authentication:** PyJWT (HS256)
- **Frontend Framework:** React 19, TypeScript, Vite
- **Styling & UI:** Vanilla CSS, Tailwind CSS, shadcn/ui primitives
- **Testing Framework:** pytest, asyncio, HTTPX, Playwright

---

## 13. Future Enhancements
1. **Live Google Workspace Connector (`GoogleConnector`):** Integration with live Gmail, Google Calendar, and Google Drive APIs via OAuth2.
2. **Multi-User Workspace Roles:** Granular team-level permissions and shared Standing Decision rule sets.
3. **Brief Exporting:** Native PDF and Markdown export for generated executive briefs.

---

## 14. Risks

| Risk ID | Risk Description | Severity | Mitigation Strategy |
|---|---|---|---|
| **R-01** | LLM API key quota exhaustion | High | Multi-key pool rotation with automatic failure detection and cooldown tracking. |
| **R-02** | Invalid JSON response from LLM | Medium | Strict Pydantic schema validation, temperature-0 retry, and fallback to context-only brief. |
| **R-03** | Unresolvable citation hallucination | High | Deterministic Grounding Gate strips unverified claims and marks remaining ones as `unverified`. |
| **R-04** | Unapproved action execution | Critical | Server-side approval guard re-reads stored decisions before execution and logs `ApprovalViolationError` if unapproved. |
| **R-05** | Network stream interruption | Low | Frontend falls back to periodic HTTP polling of `GET /runs/{id}`. |

---

## 15. Known Limitations
1. Demo workspace uses `SimulatedConnector` data fixtures rather than live production OAuth accounts.
2. System is designed for single-player personal AI workspace usage; multi-user real-time collaboration is not supported.

---

## 16. Conclusion
Praxis successfully redefines personal AI assistance by eliminating prompt engineering and chat interfaces. Through its 8-stage Goal Engine, deterministic Grounding Gate, Action Deck approval surface, and persistent Standing Decisions, Praxis provides a trustworthy, efficient, and auditable workspace operating model.
