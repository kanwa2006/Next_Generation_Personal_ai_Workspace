# PRAXIS SPRINT PLAN & BUILD EXECUTION DOCUMENT

**Project Name:** Praxis  
**Document Type:** Sprint Plan & Build Execution Document  
**Version:** 1.0  
**Methodology:** Agile Scrum / Vertical Slice Engineering  
**Hackathon:** Syntax2Code Hackathon (Problem Statement 5)  
**Date:** 06-08-2026  
**Team Name:** Team Praxis  
**Prepared By:** Team Praxis  
**Document Owner:** Bhavesh (Documentation Engineer)  

---

## 1. Sprint Goal
Develop and deliver the production-ready **Praxis** Goal-Driven Personal AI Workspace MVP for the Syntax2Code Hackathon. The sprint focuses on building an end-to-end operational platform where users state an outcome, receive a grounded executive brief and action deck, approve proposed actions, and execute mutations with real-time audit logging and reversibility.

---

## 2. Sprint Objectives
By the end of the sprint, the team aims to achieve:
1. Complete JWT authentication with memory access tokens and HTTP-only refresh token rotation.
2. Build the Workspace Connector layer (`SimulatedConnector`) integrating Mail, Calendar, Documents, and Notes.
3. Deliver the 8-Stage Goal Engine runtime pipeline (`INTERPRET` → `RETRIEVE` → `PLAN` → `GROUND` → `AWAIT_APPROVAL` → `EXECUTE` → `VERIFY` → `LEARN`).
4. Implement the single-surface Run execution workspace displaying the Brief with evidence footnotes and Action Deck cards.
5. Implement server-validated action execution, undo tokens, Standing Decisions memory management, and append-only Audit Ledger logging.
6. Provide provider key pool discovery, round-robin rotation, and automatic quota cooldown management.
7. Achieve 100% pass rate across automated pytest test suites and `scripts/verify.py` repository validation checks.

---

## 3. Sprint Scope

### In Scope
- Goal capture input and structured goal interpretation.
- Deterministic weighted context retrieval across multi-source workspace items.
- Structured LLM plan generation with explicit evidence citations.
- Deterministic Grounding Gate citation validation, unverified claim demotion, and confidence scoring.
- Single-surface Run UI (`/run/:id`) with phase transformation.
- Action Deck proposal cards displaying blast radius, reversibility badges, and confidence popovers.
- Server-side approval check enforcing zero unapproved action executions.
- Idempotent execution and 30-minute time-boxed undo for reversible actions.
- Standing Decisions pattern detection, offer prompts, and Memory management surface (`/memory`).
- Append-only Audit Ledger surface (`/ledger`) storing decisions and evidence snapshots.
- Multi-key provider discovery, health monitoring, and quota cooldown tracking.
- SSE real-time event streaming over `fetch()` + `ReadableStream`.

### Out of Scope
- Fallback chat box interface (explicitly forbidden by engineering constitution).
- Live Google Workspace OAuth2 app verification (using `SimulatedConnector` data fixtures).
- Multi-user real-time collaboration or enterprise organization RBAC.
- Vector database / RAG infrastructure (using relational SQLite database).
- Background autonomous execution without user presence.

---

## 4. Team Roles & Resource Allocation

| Team Member | Role | Primary Responsibilities | Deliverables Owned |
|---|---|---|---|
| **Kanwa Munipalle** | Team Lead, AI Systems Architect & Backend Lead | Product vision, system architecture, runtime lifecycle, AI orchestration, provider manager, Gemini integration, key pool rotation, security architecture, CLAUDE.md, ADRs | Runtime engine, provider layer, keypool, architecture docs |
| **Sree Hasini** | Frontend & UX Engineer | React 19 workspace UI, single-surface Run workflow, Memory surface, Ledger surface, responsive design, design tokens, UI animations | Frontend app shell, design system, Run surface, Memory & Ledger UI |
| **Sajida Khatun** | Backend & Platform Engineer | FastAPI routers, SQLAlchemy 2.0 ORM, SQLite database, JWT auth, refresh rotation, repository layer, service layer, Alembic baseline migration | REST APIs, database schemas, auth pipeline, OpenAPI contracts |
| **Bhavesh** | QA, Testing & Documentation Engineer | Test case planning, regression testing, API testing, end-to-end validation, README, SRS, user manual, bug reporting, release verification | Test suites (`pytest`), verification scripts, SRS, Bug Report |
| **Suravi Sehgal** | Product & Presentation Engineer | Presentation slides, architecture diagrams, user workflow diagrams, product documentation, demo script, pitch preparation, submission packaging | Pitch deck, demo script, submission documentation packaging |

---

## 5. Task Board & 11-Phase Implementation Plan Breakdown

Implementation followed the mandatory build order: `contracts → models → repositories → services → runtime/API → UI → tests → docs`.

```
Phase 0: Baseline Setup (DONE)
Phase 1: Contracts & Data Model (DONE)
Phase 2: Auth & Workspace Foundation (DONE)
Phase 3: Retrieval Engine (DONE)
Phase 4: Reasoning & Grounding Gate (DONE)
Phase 5: Action Deck & Server Guard (DONE)
Phase 6: Memory & Standing Decisions (DONE)
Phase 7: Single-Surface Run UI (DONE)
Phase 8: Workspace Home & Memory/Ledger UI (DONE)
Phase 9: Key Pool & Resilience (DONE)
Phase 10: Verification & Package Submission (DONE)
```

### Phase Details

#### Phase 0: Baseline Setup
- Repository initialization, directory structure, `.env.example`, `scripts/verify.py` boundary checker.

#### Phase 1: Contracts & Data Model
- Design freeze, frozen API contracts (`docs/06-API-CONTRACTS.md`), data model (`docs/05-DATA-MODEL.md`), single baseline Alembic migration.

#### Phase 2: Auth & Workspace Foundation
- Argon2id password hashing, JWT memory access token, refresh token rotation cookie, `WorkspaceConnector` interface and `SimulatedConnector` fixtures.

#### Phase 3: Retrieval Engine
- `RETRIEVE` stage implementation, weighted multi-source context scoring (entity overlap, recency, keyword match, participant overlap, thread continuity).

#### Phase 4: Reasoning & Grounding Gate
- `INTERPRET` and `PLAN` stages with Pydantic JSON schemas, `GROUND` stage citation validation, unverified claim demotion, and deterministic confidence formula.

#### Phase 5: Action Deck & Server Guard
- `AWAIT_APPROVAL`, `EXECUTE`, `VERIFY` stages, server-side approval re-check tripwire guard, idempotency key handling, 30-minute undo tokens.

#### Phase 6: Memory & Standing Decisions
- `LEARN` pattern detection stage, Standing Decision offer generation, plain-English rule storage, hard deletion memory endpoints.

#### Phase 7: Single-Surface Run UI
- `/run/:id` layout, Brief component with clickable evidence footnotes, Action Deck card primitives, batch decision controls, animated phase transitions.

#### Phase 8: Workspace Home & Memory/Ledger UI
- Workspace overview home screen (`GET /workspace/summary`), `/memory` rule management page, `/ledger` append-only audit trail page.

#### Phase 9: Key Pool & Resilience
- Regex key discovery (`discover_provider_keys`), `KeyPool` round-robin rotation, automatic failure tracking, cooldown management, degraded context-only brief fallback.

#### Phase 10: Verification & Package Submission
- Automated test suite validation (`pytest`), zero lint/boundary errors, submission documentation suite in `docs/submission/`.

---

## 6. Daily Scrum & Build Checkpoint Summary

| Checkpoint | Focus Area | Key Decisions & Achievements | Status |
|---|---|---|---|
| **CP-01** | Architecture Freeze | Challenged 11 brief assumptions (ADR-001 to ADR-014); established 3 reasoning units + 5 deterministic services | Passed |
| **CP-02** | Core Backend & DB | Created SQLAlchemy models, database session context, and Alembic baseline revision | Passed |
| **CP-03** | Auth & Workspace | Built Argon2id auth endpoints, refresh token rotation, and seeded `SimulatedConnector` | Passed |
| **CP-04** | Goal Engine Core | Built `RunEngine` state machine, 8-stage sequence, and Grounding Gate citation resolver | Passed |
| **CP-05** | API & Streaming | Completed REST endpoints and SSE event streaming over `fetch()` + `ReadableStream` | Passed |
| **CP-06** | Frontend Run Surface | Implemented single-surface `/run/:id` layout with interactive Action Deck cards | Passed |
| **CP-07** | Resilience & Tests | Completed 40 automated test suites; validated key pool cooldown and degraded fallbacks | Passed |
| **CP-08** | Final Verification | Ran `scripts/verify.py` checks, rehearsed demo script, and generated submission documentation | Passed |

---

## 7. Risks Identified & Mitigation Matrix

| Risk ID | Identified Risk | Impact | Prevention / Mitigation | Status |
|---|---|---|---|---|
| **R-01** | Provider quota exhaustion mid-demo | Critical | Implemented multi-key `KeyPool` with dynamic discovery and automatic cooldown | Mitigated |
| **R-02** | LLM outputs invalid JSON schema | Medium | Pydantic validation, temp-0 retries, and fallback to context-only brief | Mitigated |
| **R-03** | Scope creep into chat window | High | Hard engineering rule in `CLAUDE.md`; Product Steward scope cut authority | Mitigated |
| **R-04** | Multi-screen navigation lag | Medium | Single Run surface transforming in place (`/run/:id`) | Mitigated |
| **R-05** | Unresolvable citation hallucination | High | Grounding Gate citation stripping and unverified claim demotion | Mitigated |
| **R-06** | Demo Wi-Fi disconnect | High | Backend/frontend run locally; offline `SimulatedConnector` fixtures | Mitigated |
| **R-07** | Team misdescribes simulated data | Medium | Active connector label in UI header at all times | Mitigated |

---

## 8. Definition of Ready (DoR) & Definition of Done (DoD)

### Definition of Ready (DoR)
A task is ready for implementation only when:
- Requirements match frozen contracts in `docs/`.
- File ownership is assigned to a single developer.
- Impacted API endpoints and schemas are defined.

### Definition of Done (DoD)
A feature is complete only when:
- Implemented strictly per frozen contracts.
- Both backend and frontend work end-to-end.
- Failure path is implemented and tested (not happy path only).
- `scripts/verify.py` passes.
- Automated tests pass, including failure-path test.
- No `TODO`, commented-out code, or raw `print` statements.
- Affected documentation in `docs/` updated in same change.

---

## 9. Sprint Outcome & Hackathon Rubric Alignment

```
+-------------------------------------------------------------------------+
| HACKATHON RUBRIC ALIGNMENT (TOTAL SCORE TARGET: 90%+)                   |
+-------------------------------------------------------------------------+
| 1. Originality (30% Weight)           : Brief + Action Deck + Standing  |
|                                         Decisions (No Chat Box)         |
| 2. Product Vision (25% Weight)        : "The AI Proposes. Human Decides.|
|                                         Decisions Become Policy."       |
| 3. Technical Architecture (20% Weight): 8-Stage Deterministic Engine +  |
|                                         Grounding Gate + Key Pool       |
| 4. Practical Usefulness (15% Weight)  : Evidence Footnotes + Blast      |
|                                         Radius + Undo + Audit Ledger    |
| 5. Presentation (10% Weight)          : Single-Surface Run Workflow +   |
|                                         4-Minute Scripted Story         |
+-------------------------------------------------------------------------+
```

---

## 10. Sprint Conclusion
The Praxis development sprint has been completed successfully within schedule constraints. All core features—including auth, multi-source retrieval, LLM reasoning, Grounding Gate, single-surface Run UI, Action Deck approval, server execution guards, Standing Decisions memory, Audit Ledger logging, and multi-key provider resilience—have been fully implemented, tested, and verified.
