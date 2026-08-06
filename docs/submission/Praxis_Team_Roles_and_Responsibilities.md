# PRAXIS TEAM ROLES & RESPONSIBILITIES DOCUMENT

**Project Name:** Praxis  
**Document Type:** Team Roles & Responsibilities Document  
**Version:** 1.0  
**Methodology:** Agile Scrum / Disjoint Ownership Engineering  
**Hackathon:** Syntax2Code Hackathon (Problem Statement 5)  
**Date:** 06-08-2026  
**Prepared By:** Team Praxis  
**Document Owner:** Bhavesh (Documentation Engineer)  

---

## 1. Purpose
This document defines the structure, individual roles, technical responsibilities, file ownership, governance rules, and deliverables of each team member in **Team Praxis**.

To maintain maximum build speed, zero merge conflicts, and clear accountability during the hackathon, Team Praxis operated under a **disjoint single-owner codebase model** (`CLAUDE.md §4.2`). No path in the codebase had two owners, and no path had zero owners.

---

## 2. Team Structure & Ownership Matrix

| Team Member | Role | Primary Technical Focus | Subsystem Paths Owned |
|---|---|---|---|
| **Kanwa Munipalle** | Team Lead, AI Systems Architect & Backend Lead | Product Vision, Architecture, Runtime Lifecycle, AI Orchestration, Key Pool Rotation, Security Architecture | `docs/03`–`docs/08`, `docs/adr/**`, `scripts/verify.py`, `backend/app/runtime/**`, `backend/app/providers/**`, `backend/app/connectors/**`, `backend/app/ports/**` |
| **Sree Hasini** | Frontend & UX Engineer | Workspace UI, Run Workflow, Memory Page, Ledger Page, Responsive Design, Accessibility, Apple/Linear Design Language | `docs/02`, `frontend/src/**` (design system tokens, components, views) |
| **Sajida Khatun** | Backend & Platform Engineer | FastAPI Backend, SQLAlchemy ORM, SQLite DB, Auth, Refresh Token Rotation, Repositories, Services, Migrations | `backend/app/{core,db,models,schemas,repositories,services,api}/**`, `alembic/**` |
| **Bhavesh** | QA, Testing & Documentation Engineer | Test Cases, Regression Testing, API Testing, E2E Validation, README, SRS, Bug Reports, Release Verification | `backend/tests/**`, verification report, submission documentation suite (`docs/submission/**`) |
| **Suravi Sehgal** | Product & Presentation Engineer | Presentation Slides, Architecture Diagrams, User Workflow Diagrams, Pitch Preparation, Demo Script | `docs/00`, `docs/01`, `docs/09`, `docs/11`, `docs/12`, demo script, submission packaging |

---

## 3. Responsibilities by Role

### Member 1: Kanwa Munipalle
- **Role:** Team Lead, AI Systems Architect & Backend Lead
- **Technical Responsibilities:**
  - Designed the overall Praxis modular monolith system architecture and 8-stage runtime lifecycle.
  - Implemented the core Goal Engine (`RunEngine`) state machine (`INTERPRET` → `RETRIEVE` → `PLAN` → `GROUND` → `AWAIT_APPROVAL` → `EXECUTE` → `VERIFY` → `LEARN`).
  - Built the `ProviderManager` and `KeyPool` multi-key discovery, round-robin rotation, and automatic quota cooldown tracking.
  - Implemented the deterministic Grounding Gate citation verification and confidence score calculator.
  - Authored the Praxis Engineering Constitution (`CLAUDE.md`) and Architectural Decision Records (`docs/adr/`).
  - Coordinated final backend/frontend integration and demo environment preparation.
- **Deliverables Owned:** `RunEngine`, `ProviderManager`, `KeyPool`, `Grounder`, `CLAUDE.md`, ADRs.

---

### Member 2: Sree Hasini
- **Role:** Frontend & UX Engineer
- **Technical Responsibilities:**
  - Designed the user experience specification adhering to an Apple / Linear design language aesthetic.
  - Built the single-surface Run execution workflow (`/run/:id`), eliminating screen navigation between planning, approval, and execution.
  - Created the interactive Action Deck card primitives displaying blast radius, reversibility badges, and computed confidence popovers.
  - Implemented the Workspace Home overview, Memory rule management page (`/memory`), and append-only Audit Ledger page (`/ledger`).
  - Enforced accessibility standards (keyboard navigation, visible focus indicators, high contrast) across all UI components.
  - Integrated client-side Server-Sent Events (SSE) streaming over `fetch()` + `ReadableStream`.
- **Deliverables Owned:** React frontend application shell, Run surface UI, Action Deck cards, Memory UI, Ledger UI, design tokens (`tokens.css`).

---

### Member 3: Sajida Khatun
- **Role:** Backend & Platform Engineer
- **Technical Responsibilities:**
  - Developed the FastAPI REST API framework, Pydantic v2 validation schemas, and custom error handlers.
  - Implemented the relational database layer using SQLAlchemy 2.0 ORM and SQLite3 database.
  - Built the authentication pipeline featuring Argon2id password hashing, memory access tokens, and HTTP-only refresh token rotation with reuse detection.
  - Created repository and service layer abstractions enforcing `user_id` filtering on every database operation.
  - Generated the single baseline Alembic database migration revision.
  - Implemented API security middleware, CORS configuration, and security headers (`CSP`, `X-Frame-Options`, `nosniff`).
- **Deliverables Owned:** FastAPI routers (`/auth`, `/workspace`, `/runs`, `/memory`, `/ledger`, `/system`), SQLAlchemy models, Alembic migrations, auth service.

---

### Member 4: Bhavesh
- **Role:** QA, Testing & Documentation Engineer
- **Technical Responsibilities:**
  - Authored automated unit, integration, and security test suites using `pytest` and HTTPX client.
  - Conducted end-to-end regression testing across authentication, key pool rotation, grounding citation stripping, and server-side execution guards.
  - Maintained repository integrity and enforced boundary lint checks via `scripts/verify.py`.
  - Authored project documentation artifacts including `README.md`, Software Requirements Specification (`Praxis_SRS_v1.0.md`), API Documentation (`Praxis_API_Documentation.md`), and Bug Report (`Praxis_Bug_Report.md`).
  - Performed final release verification ensuring zero failing tests before hackathon submission.
- **Deliverables Owned:** Automated test suite (`backend/tests/`), verification scripts, SRS, API docs, Test Cases doc, Bug Report doc.

---

### Member 5: Suravi Sehgal
- **Role:** Product & Presentation Engineer
- **Technical Responsibilities:**
  - Defined product vision, MoSCoW feature prioritization, persona specifications, and rubric alignment strategies.
  - Created high-resolution system architecture diagrams, user workflow schematics, and runtime stage flowcharts.
  - Authored the four-minute hackathon demo script (`docs/12-DEMO-SCRIPT.md`) beat by beat.
  - Prepared pitch deck slides highlighting Praxis's originality (Brief + Action Deck + Standing Decisions, no chat box).
  - Managed final submission packaging, deliverable verification, and presentation rehearsal timing.
- **Deliverables Owned:** Pitch deck, product vision docs, demo script, submission packaging.

---

## 4. Shared Responsibilities & Governance Rules

All team members operated under the **10 Core Rules of Praxis Engineering**:
1. **No Chat Box:** The interaction model is goal → brief → decision → execution.
2. **Human Decides, Executor Obeys:** Nothing executes without a stored approval record in the database.
3. **Three Model Calls:** Only `INTERPRET`, `PLAN`, and `LEARN` talk to an LLM. Everything else is deterministic software.
4. **No Claim Without Citation:** Factual claims resolve to real source artifacts or render as `unverified`.
5. **Configuration, Never Code:** Models, timeouts, and API keys are configured via `.env`—never literals in logic.
6. **Honesty About Workspace:** Active connector is labelled in UI header at all times.
7. **Exclusive Code Ownership:** One owner per directory. No editing another member's files without a change request.
8. **Always Runnable:** Every commit leaves both apps runnable and `scripts/verify.py` passing.
9. **Design Freeze:** Data model, API contract, and runtime stage sequence are frozen post-Phase 1.
10. **Ship One Workflow Completely:** Cut breadth, never depth or safety failure paths.

---

## 5. Collaboration Workflow & Artifact Communication

Team members communicated through formal project artifacts rather than unrecorded verbal assumptions:

| Communication Goal | Artifact Channel | Owner |
|---|---|---|
| Architectural Decisions | `docs/adr/ADR-*.md` | Kanwa Munipalle |
| API Contracts | `docs/06-API-CONTRACTS.md` | Sajida Khatun |
| Database Schema | `docs/05-DATA-MODEL.md` | Sajida Khatun |
| Screen Workflow | `docs/02-USER-WORKFLOW.md` | Sree Hasini |
| Runtime Contracts | `RunState` (`backend/app/runtime/state.py`) | Kanwa Munipalle |
| Design Tokens | `frontend/src/design/tokens.css` | Sree Hasini |

---

## 6. Change Request & Code Ownership Boundary Protocol

To modify code outside an assigned subsystem, team members followed the change request protocol:
1. State the exact impact (affected files and frozen contracts).
2. Submit a change request detailing rationale and breakages if unfulfilled.
3. Subsystem owner accepts or rejects request.
4. Subsystem owner implements the change and updates affected documentation in the same commit.
5. Perform Gate S security review if changes touch auth, secrets, or database logic.

---

## 7. Contribution & Deliverable Summary

| Team Member | Subsystem Contribution | Key Artifact Delivered | Verification Status |
|---|---|---|---|
| **Kanwa Munipalle** | Runtime Engine & KeyPool | `RunEngine`, `KeyPool`, Grounder, ADRs | `test_engine_pipeline.py` PASS |
| **Sree Hasini** | Frontend Workspace & Run UI | Single-surface `/run/:id`, Action Deck cards | E2E UX Verified PASS |
| **Sajida Khatun** | FastAPI Backend & Database | REST Routers, ORM Models, Refresh Cookie Auth | `test_auth.py` PASS |
| **Bhavesh** | QA Suite & Submission Docs | 40 pytest suites, `verify.py`, Submission Docs | `scripts/verify.py` PASS |
| **Suravi Sehgal** | Pitch Deck & Product Story | Demo Script, Pitch Deck, Packaging | Hackathon Submission Ready |

---

## 8. Team Performance Evaluation

### Validation Gates Checklist
- **Gate A (Architecture):** Passed — Clean modular monolith boundaries; 14 ADRs recorded.
- **Gate S (Security):** Passed — Argon2id password hashing; memory JWT access tokens; `HttpOnly` refresh token rotation; server-side execution guard verified.
- **Gate X (Experience):** Passed — Single-surface Run workflow; 100% keyboard operable; zero raw hex colors in components.
- **Gate B (Backend):** Passed — Service layer separation; repositories enforce `user_id` on all queries.
- **Gate F (Frontend):** Passed — Generated API types used; optimistic states reconciled cleanly.
- **Gate R (Runtime):** Passed — Model calls limited to 3 named stages; offline fallback against `FakeLLMProvider` verified.
- **Gate T (Test & Demo):** Passed — 40 automated tests passing; demo rehearsed 3x without failure.

---

## 9. Conclusion
Team Praxis demonstrated high engineering discipline, clear responsibility delegation, and strict adherence to architectural contracts. By combining specialized individual ownership with rigorous automated testing and governance rules, the team delivered a polished, secure, and production-ready submission suite for the Syntax2Code Hackathon.
