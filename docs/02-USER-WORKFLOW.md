# User Workflow & Experience Specification

> This is the specification the interface is built against. Where it conflicts with a visual instinct during
> implementation, this document wins. Where it conflicts with the frozen API contract, `docs/06-API-CONTRACTS.md`
> wins and this document gets an update.

---

## 1. The governing rule

Every screen answers exactly one question.

| Surface | The one question | Emotion we are engineering |
|---|---|---|
| Sign in | Is this you? | Unremarkable — get out of the way |
| **Workspace** | What deserves your attention? | Orientation, calm, "I'm on top of this" |
| **The Run** | Do you agree? | Focus, then confidence, then relief |
| **Ledger** | What happened, and why? | Accountability, "I can prove this" |
| **Memory** | What does Praxis know about me? | Control, "I can take this back" |

Four surfaces plus auth. If a sixth is proposed during the build, it must displace one of these.

---

## 2. Information architecture

```mermaid
graph TD
    A["/auth<br/>Sign in"] --> B["/ — Workspace<br/><i>What needs you</i>"]
    B -->|"⌘K · state a goal"| C["/run/:id — The Run"]
    B -->|"resume in-flight"| C
    B --> D["/ledger<br/><i>What happened</i>"]
    B --> E["/memory<br/><i>What Praxis knows</i>"]
    C -->|"completed"| B
    C -.->|"footnote clicked"| F["Evidence drawer<br/><i>overlay, not a route</i>"]
    D -.-> F
    E -->|"revoke a rule"| E

    style C fill:#1a1a1f,stroke:#6b7cff,color:#fff
    style B fill:#141416,stroke:#3a3a40,color:#fff
```

**Four routes. One overlay.** The evidence drawer is deliberately not a route — verifying a claim must never cost
you your place.

---

## 3. The critical correction: the Run is one surface

The supplied brief proposed separate Planning, Approval, Execution, and Completion screens. That is four navigations
inside a single decision. Rejected.

`/run/:id` has **five phases that transform in place.** The URL never changes. Nothing unmounts. The user's eyes
never have to re-find anything.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Orchestrating: goal submitted
    Orchestrating --> Deciding: plan grounded
    Deciding --> Executing: at least one action approved
    Deciding --> Closed: everything rejected
    Executing --> Outcome: all actions settled
    Outcome --> Learning: standing decision offered
    Learning --> [*]
    Outcome --> [*]: nothing to learn

    Orchestrating --> Failed: unrecoverable
    Executing --> Outcome: partial failure (still settles)
    Failed --> [*]
```

| Phase | Left column | Right column |
|---|---|---|
| Orchestrating | Narrated progress, evidence appearing live | Skeleton deck |
| Deciding | **The Brief** — narrative with footnotes | **The Action Deck** — decision cards |
| Executing | The Brief (dimmed, still readable) | Cards animate into execution states in place |
| Outcome | The Brief with a "what changed" summary appended | Cards settle into results with undo affordances |
| Learning | Unchanged | A single Standing Decision offer slides in |

---

## 4. Complete user journey

```mermaid
sequenceDiagram
    actor U as Priya
    participant W as Workspace
    participant R as The Run
    participant E as Praxis engine
    participant M as Memory

    U->>W: Opens Praxis (first thing, morning)
    W-->>U: 3 things need attention · 0 in flight
    U->>W: ⌘K "Get me ready for tomorrow's Northwind review"
    W->>R: navigate to /run/:id
    R->>E: POST /runs  → SSE opens

    E-->>R: "Reading your goal"        (Interpret · ~0.9s)
    E-->>R: "Found 14 related items"   (Retrieve · deterministic, ~120ms)
    E-->>R: evidence cards appear one by one
    E-->>R: "Building a plan"          (Plan · ~2.4s)
    E-->>R: "Checking every claim"     (Ground · deterministic)
    E-->>R: plan.ready

    R-->>U: The Brief + 5 action cards
    Note over U: reads for ~40s, opens footnote 4
    U->>R: approve 3 · edit 1 · reject 1
    R->>E: POST /decisions → POST /execute
    E-->>R: per-action status, live
    R-->>U: Outcome: 4 done, 1 rejected, undo available

    E->>M: proposes standing decision
    R-->>U: "Stop proposing calendar changes after 18:00?"
    U->>M: Make it a rule
    M-->>U: visible in /memory, deletable forever
```

---

## 5. Screen specifications

### 5.1 First launch & onboarding

**No tutorial. No carousel. No walls of text.** Onboarding is three moments, total time under 45 seconds.

1. **Sign in** — email + password, one card, centred. Nothing else on screen.
2. **Workspace seeding** — a single full-bleed line while the demo workspace initialises:
   *"Setting up your workspace — 4 sources, 9 days of history."* Roughly 1.2s, honest about what it is.
3. **The only instruction we ever give:** the Workspace loads with the goal bar focused and one line of placeholder
   text — *"Tell Praxis what you want done. Not how."* — plus three tappable example goals drawn from the actual
   seeded workspace, so the first attempt cannot fail.

The product teaches itself by being used once. If a teammate proposes a tour, the answer is no.

---

### 5.2 Workspace (`/`) — *"What deserves your attention?"*

**This must not look like ChatGPT.** No centred chat box, no message history, no send button.

```
┌──────────────────────────────────────────────────────────────────────┐
│  Praxis                                Wednesday · Demo Workspace ⓘ  │  ← source badge, always
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   Good morning, Priya                                                │
│   3 things want your attention today.                                │
│                                                                      │
│   ┌────────────────────────────────────────────────────────────┐    │
│   │  ⌘K   Tell Praxis what you want done. Not how.             │    │  ← goal bar, not a chat input
│   └────────────────────────────────────────────────────────────┘    │
│      Prepare tomorrow's Northwind review  ·  Catch up on this week    │  ← seeded, always succeed
│                                                                      │
│   ── NEEDS YOU ─────────────────────────────────────────────────     │
│   ●  A commitment to Northwind is 9 days old and unfulfilled         │
│   ●  Tomorrow's review has no agenda                                 │
│   ●  Pricing v3 exists but was never shared                          │
│                                                                      │
│   ── IN FLIGHT ─────────────────────────────────────────────────     │
│   (empty state: "Nothing running. That's the goal.")                 │
│                                                                      │
│   ── RECENTLY ──────────────────────────────────────────────────     │
│   ✓ Fri  Sent 2 follow-ups, blocked 90 min  ·  4 approved, 1 declined │
└──────────────────────────────────────────────────────────────────────┘
```

**Design decisions:**
- The **Attention list is generated by deterministic rules over the entity graph**, not by a model. It must be
  instant and identical on every load — a home screen that thinks is a home screen that stalls.
- Attention items are *observations*, not actions. Clicking one pre-fills the goal bar; it never starts a run.
  The user always initiates.
- "In flight" empty state reads *"Nothing running. That's the goal."* — the product's philosophy in four words.

---

### 5.3 The Run (`/run/:id`) — *"Do you agree?"*

#### Phase A — Orchestrating

Never the word "Loading". The system narrates what it is doing, in the user's vocabulary:

```
   Reading your goal                                    ✓  0.9s
   Gathering context from 4 sources                     ✓  14 items
   ├ mail        6      ├ calendar   3
   ├ documents   3      └ notes      2
   Building a plan                                      ⋯
   Checking every claim against its source
   Preparing recommendations
```

Each completed line settles with its real cost. Evidence chips fade in on the left as they are found — the user
watches context accumulate. **Cancel is always available** and always instant.

*Emotion target: "something competent is happening on my behalf."* Not "please wait."

#### Phase B — Deciding

```
┌─────────────────────────────────────┬────────────────────────────────┐
│  THE BRIEF                          │  5 PROPOSED ACTIONS            │
│  ─────────────────────────────      │  ────────────────────────      │
│                                     │                                │
│  Tomorrow's Northwind review        │  ┌──────────────────────────┐  │
│  9:30–10:15 with Ravi Menon and     │  │ ① Send revised pricing   │  │
│  two others.¹                       │  │    sheet to Ravi         │  │
│                                     │  │                          │  │
│  The agenda item "commercials" is   │  │ Why  You committed to    │  │
│  unresolved. On 27 July you told    │  │      this on 27 Jul; it  │  │
│  Ravi you would send revised        │  │      was never sent ⁴ ⁷  │  │
│  pricing "by the end of that        │  │                          │  │
│  week."⁴ Pricing v3 was created on  │  │ Touches  1 thread,       │  │
│  29 July⁵ but has never been        │  │          1 doc share     │  │
│  shared with anyone outside the     │  │ Leaves   calendar, other │  │
│  team.⁶ No reply was ever sent on   │  │          recipients      │  │
│  that thread.⁷                      │  │ Undo     30 minutes ⟲    │  │
│                                     │  │ Confidence  0.86  ⓘ      │  │
│  ⚠ One claim could not be verified  │  │                          │  │
│    and has been marked below.       │  │ [Approve] [Edit] [✕] [◷] │  │
│                                     │  └──────────────────────────┘  │
│  ─────────────────────────          │  ┌──────────────────────────┐  │
│  ¹ Calendar · Northwind Q3 Review   │  │ ② Draft agenda …         │  │
│  ⁴ Mail · "Re: Q3 commercials"      │  └──────────────────────────┘  │
│  ⁵ Doc · Northwind Pricing v3       │                                │
│                                     │  ── Approve all reversible ──  │
│  Reading time ≈ 40 s                │     (2 actions need you        │
└─────────────────────────────────────┴──────individually)─────────────┘
```

**Rules that are not negotiable:**

| Rule | Reason |
|---|---|
| Every factual sentence in the Brief carries a footnote | A claim without a source is not evidence |
| Hovering a footnote highlights the sentences it supports; clicking opens the drawer | Verification must cost two seconds, not two clicks and a scroll |
| Unverifiable claims render greyed with a struck-through marker, never silently dropped | Honesty about the system's limits *is* the trust feature |
| The Brief has a hard reading-length budget (~180 words) and shows the estimate | If it takes longer to read than to do, we failed |
| `irreversible` actions are excluded from "Approve all" and get a distinct border | Bulk approval must never be able to cause permanent harm |
| Confidence is a link, not a number — it opens the formula | An unexplained score is worse than no score |
| Rejecting requires no reason, but offers a one-tap reason chip | Friction on "no" is coercive; the chip is what feeds Standing Decisions |

**Typography note:** the Brief is set in a serif at a 68-character measure. The Action Deck is set in the UI sans.
This is the whole visual thesis in one decision — *the left side is a document you read, the right side is an
instrument you operate.* No chatbot has ever looked like this.

#### Phase C — Executing

Cards do not navigate away. Each transitions in place through
`queued → running → done | failed | skipped`, with a hairline progress rule and the real elapsed time.

- Failures show **what succeeded first**, then the failure, then a single **Retry**.
- A failed action never blocks an independent one.
- No toasts. No notification spam. The card is the notification.

#### Phase D — Outcome

The Brief gains a **What changed** block at the top: created, updated, sent, scheduled — each linking to the real
artifact in the drawer. Every reversible action keeps its **⟲ Undo** with a live countdown. Rejected actions remain
visible with their reason; they are part of the record, not a mistake to hide.

#### Phase E — Learning

At most **one** Standing Decision offer per run. Ever. Two would make the product feel needy.

```
  ┌──────────────────────────────────────────────────┐
  │  You've declined evening calendar changes twice.  │
  │                                                   │
  │  Stop proposing calendar changes after 18:00?     │
  │                                                   │
  │  [ Make it a rule ]      [ Just this once ]       │
  └──────────────────────────────────────────────────┘
```

Accepting writes a plain-English rule to `/memory`. Declining records nothing and never asks about that pattern
again this session.

---

### 5.4 Ledger (`/ledger`) — *"What happened, and why?"*

A reverse-chronological, append-only record. One row per decision, expandable to the evidence **as it stood at
decision time** — not as it stands now. That distinction is what makes it a ledger rather than a history list.

Filters: outcome (approved / rejected / failed / undone), date, entity. Nothing is editable. Nothing is deletable.

*Emotion target: "I could defend any of these decisions in a review."*

---

### 5.5 Memory (`/memory`) — *"What does Praxis know about me?"*

Two sections, both plain English, both fully deletable:

- **Standing decisions** — *"Never propose calendar changes after 18:00."* · *"Ravi Menon prefers short emails."*
  Each shows the run it came from and a **Revoke** control.
- **What I've learned** — projects, recurring contacts, communication style. Each with provenance and a delete
  control.

Deleting is instant and permanent — no "are you sure", no soft delete. **Memory the user cannot delete is
surveillance.** The empty state reads: *"Praxis hasn't learned anything about you yet. It will, and you'll see all
of it here."*

---

## 6. Empty, loading, and error states

| State | Copy | Design intent |
|---|---|---|
| No runs yet | "Nothing running. That's the goal." | The philosophy, stated where it costs nothing |
| No memory yet | "Praxis hasn't learned anything yet. It will, and you'll see all of it here." | Sets the privacy expectation before there is anything to fear |
| No attention items | "Nothing needs you right now." | Calm, not congratulatory. No confetti. |
| Empty ledger | "Your decisions will be recorded here — permanently." | Frames the ledger as accountability from the first view |
| Loading a list | Skeletons matched to real row geometry | Never a spinner; never layout shift |
| Provider unavailable | "Praxis can't reach its reasoning service. Your workspace and history are safe. Retry?" | Names what is *safe* before what is broken |
| Plan failed | "I gathered your context but couldn't build a reliable plan. Here's what I found — you can retry or start from this." | Partial value is still value; never a dead end |
| Action failed | "2 of 3 done. Sending to Ravi failed: the thread was moved. Retry?" | Successes first, cause in plain language, one clear next step |

**Universal error rule:** never show a stack trace, an HTTP status, or an exception class. Every failure states
*what happened · what still worked · what to do next*. Every error carries a `request_id` in small type for the
team, and nothing else technical.

---

## 7. Micro-interactions

Restraint is the brief. Motion exists to explain causality, never to entertain.

| Interaction | Behaviour | Duration |
|---|---|---|
| Orchestration line completes | Checkmark draws, line settles up 2px | 180 ms |
| Evidence chip found | Fade + 4px rise, staggered 40 ms | 160 ms |
| Footnote hover | Supported sentences get a warm underlay | 120 ms |
| Card approved | Border → positive, subtle scale to 0.99 and back | 200 ms |
| Card rejected | Desaturates and drops 40% opacity in place — never disappears | 200 ms |
| Execution running | 1px indeterminate rule at card top | continuous |
| Undo countdown | Numeric, not a shrinking bar | 1 s ticks |
| Run completes | Nothing. No confetti, no sound. | — |

Standard easing `cubic-bezier(0.2, 0, 0, 1)`. Everything obeys `prefers-reduced-motion: reduce` by collapsing to
opacity-only or no transition.

**Why no completion celebration:** the product's entire claim is that this was routine work that should not have
required you. Celebrating it undermines the thesis. The reward is the Outcome block, not a party.

---

## 8. Accessibility — mandatory, not a phase

| Requirement | Implementation |
|---|---|
| Keyboard-complete | Every action reachable without a mouse; the full demo is performable from the keyboard |
| Key bindings | `⌘K` goal · `J`/`K` move between cards · `A` approve · `X` reject · `E` edit · `Esc` close drawer |
| Focus visible | 2px accent ring, never `outline: none` |
| Screen readers | Orchestration is an `aria-live="polite"` region; cards are `<article>` with labelled decision buttons; the drawer is a focus-trapped `role="dialog"` with restore-on-close |
| Contrast | ≥ 4.5:1 body, ≥ 3:1 large and UI edges — verified, not assumed |
| Colour independence | Risk and status carry an icon **and** a text label; colour never encodes meaning alone |
| Targets | ≥ 44×44 px for every decision control |
| Motion | `prefers-reduced-motion` honoured globally |
| Responsive | ≥ 1024px: two columns · < 1024px: Brief above Deck, decisions sticky at the bottom |

Judges frequently test keyboard navigation. Being fully operable from the keyboard is also the fastest way to run
the demo.

---

## 9. Perceived performance

| Moment | Budget | Technique |
|---|---|---|
| Route transition | < 100 ms | Prefetched, route-level code split |
| Workspace first paint | < 400 ms | Single summary endpoint, skeleton-first |
| Run first feedback | < 300 ms | Run row created and SSE opened *before* any model call |
| Plan ready | 3–6 s | 2 model calls, not 8; retrieval is deterministic |
| Decision → visible execution | < 100 ms | Optimistic card state; reconciled by the stream |
| Undo | < 200 ms | Undo token resolved locally against the connector |

**The rule that makes this feel fast:** the user gets a URL and a live narration in under 300 ms. Nothing after that
is dead air, because the system is always telling them what it is doing and always lets them cancel.

---

## 10. Design language

| Token | Value | Rationale |
|---|---|---|
| Canvas | `#0B0B0C` | Near-black; makes the Brief read like paper on a desk |
| Surface | `#141416`, raised `#1A1A1D` | Two levels only. Depth is a hierarchy tool, not a texture |
| Hairline | `rgba(255,255,255,0.08)` | Structure without weight |
| Text | `#F2F2F3` / `#9A9AA0` / `#66666C` | Three levels only |
| Accent | Single indigo, used for focus and the active phase **only** | — |
| Semantic | positive / caution / destructive, reserved **exclusively** for decision and risk state | If colour only ever means "decision state," the interface reads as an instrument |
| Brief type | Serif, 17px, 1.65 line-height, 68ch measure | This is a document, not a message |
| UI type | Inter/system sans, 14px base | This is an instrument |
| Grid | 8px | — |
| Radius | 10px surfaces, 8px controls | — |
| Shadow | One elevation, used only for the drawer | Flat by default; shadow means "on top of," nothing else |

Fonts are **self-hosted**. No CDN — the demo must survive a hostile network.

---

## 11. Why each surface exists

| Surface | Delete it and… |
|---|---|
| Workspace | The user has no reason to open Praxis before they already have a task — the product becomes a tool, not a workspace |
| The Run | There is no product |
| Ledger | Trust becomes a claim we make rather than a property the user can verify |
| Memory | Learning becomes something done *to* the user instead of *with* them — and the privacy story collapses |
| Evidence drawer | Footnotes become decoration |

Every surface earns its place. If a proposed screen cannot answer this question, it does not ship.
