# Presentation Script — Bhavesh

**Role:** QA, Testing & Documentation Engineer
**Segment:** Approval → Execution → Undo → Standing Decisions → Memory → Ledger → Testing & Trust
**Target time:** ~90 seconds
**This is the trust segment — the heart of the entire product. Slow down here more than anywhere else in the presentation.**

---

## Before you speak

**Screen to display:** The Run page, now showing the finished Brief on the left and the Action Deck on the right — two proposed action cards (typically something like "Send revised pricing to Ravi" and "Create a prep note"), each with rationale, blast radius, reversibility, and a confidence percentage.

**Body language:** This is a decision-making moment — physically slow your gestures down here. Don't rush the click on "Approve." Let the audience see you *deciding*, not just clicking through a demo script.

---

## Speaking script

*(Point at a footnote number next to a claim in the Brief.)*

> "Before I decide anything, look at this. Every factual sentence in this brief has a footnote — not decoration, an actual link."

*(Click a footnote — the evidence drawer opens showing the real underlying email or document.)*

> "That's the real source. If Praxis can't point at a real artifact for a claim, that claim doesn't get to stand as fact — it renders greyed out and marked unverified instead. We built a whole stage of the pipeline, called Ground, whose only job is enforcing this. Nothing is presented as true just because a model said it confidently."

*(Close the drawer. Point at the action cards.)*

> "Now the actual decision. Each card tells me what it'll do, why, exactly what it touches, what it explicitly leaves alone, whether I can undo it, and a confidence score I can click to see how it was actually computed — not a number the model made up about itself, a number calculated from real signals: how many sources back this claim, how recent they are, whether every citation actually resolved."

*(Click Approve on the first card. Click Reject or Later on the second, if there is one — narrate the difference.)*

> "I can approve, reject, edit, or defer each one individually. And notice — if any of these were irreversible, it couldn't be bulk-approved. That's enforced by the server, not just hidden in the UI. Somebody calling our API directly, bypassing this screen entirely, still can't execute anything without an approval record actually stored in the database first. We call that the approval violation tripwire, and we deliberately tried to break it during testing."

*(Click Execute.)*

> "Now it executes — only what I approved."

*(Point at the card transitioning to "Done" with an Undo link.)*

> "Done. And still reversible for thirty minutes."

*(Click Undo on the reversible card.)*

> "Watch — undone. Instantly. That undo token comes from the same layer that executed the action — it's not a guess about how to reverse something, it's a real capability of the connector."

*(Navigate to `/memory`.)*

> "One more thing that makes this different from every other AI tool you've used. When I reject the same *kind* of action twice, Praxis doesn't ask the same question forever — it offers to turn that pattern into a permanent rule."

*(Point at an existing Standing Decision entry, e.g. "Stop proposing update event actions after 18:00?")*

> "This is a real rule Praxis learned from an earlier session — plain English, and I can revoke it with one click, any time. Most AI products ask you the same thing forever. This one gets quieter the more you use it."

*(Navigate to `/ledger`.)*

> "And every decision I've ever made — approved, rejected, executed, undone — lives here, permanently, with the evidence frozen exactly as it looked the moment I decided. Six months from now, if someone asks 'why did this happen,' this page has the answer."

*(Close on testing — pull back to the team-wide reliability story.)*

> "None of this is a hope. It's forty automated backend tests — authentication, key rotation, citation grounding, the approval guard specifically — plus a boundary linter that fails the build if anyone breaks these architectural rules. We even validated the provider layer live against the real Gemini API and caught real bugs doing it, which are documented in our bug report, not swept under the rug."

*(Hand off, look toward Suravi.)*

> "That's the loop — propose, decide, execute, remember. Suravi will close us out on why that loop matters."

---

## How to explain trust (the underlying idea, in case a judge pushes)

Trust in Praxis isn't a claim — it's structural, built from five separate guarantees:
1. **No claim without a citation** — enforced by the Ground stage, not a suggestion to the model.
2. **No action without approval** — enforced server-side, re-checked at execution time, not just a disabled button.
3. **Reversibility comes from the connector, never the model** — the system never gets to decide for itself what's undoable.
4. **Confidence is computed, not self-reported** — a model rating its own certainty is not a measurement.
5. **The ledger cannot be edited** — accountability that could be deleted wouldn't be accountability.

## How to explain testing

- **40 automated backend tests** covering authentication, refresh-token rotation and reuse detection, key pool rotation and cooldown, citation grounding, the full offline runtime pipeline, and the server-side approval guard specifically.
- **`scripts/verify.py`** — a boundary linter that mechanically fails the build if architectural rules are broken (for example, if the Gemini SDK is imported anywhere outside its one designated file, or if a database session is used outside the repository layer).
- **Live validation against the real Gemini API**, not just mocked tests — this is where we found and fixed genuine issues (see the bug report), which we consider a strength of our process, not something to hide.

## How to explain documentation

> "Every architectural decision in this project has a written record — fourteen Architecture Decision Records explaining not just what we built, but what we rejected and why. That's not for judges — that's so any of the five of us could pick up any part of this system without guessing."

---

## Possible judge questions

**Q: "What happens if execution fails partway through?"**
> A: "Each action executes independently — one failing doesn't block the others. You'd see exactly which ones succeeded, which failed, and why, in plain language, with a retry option. We never present a partial failure as a full success."

**Q: "Can a user delete the ledger to hide something?"**
> A: "No — and that's deliberate. Memory, the things Praxis learned about you, is fully deletable, because that's your data. But the record of what you actually approved is permanent. We tell the user that distinction explicitly in the interface."

**Q: "How rigorous is 'forty tests,' really?"**
> A: "They cover the failure paths specifically, not just the happy path — token reuse attacks, quota exhaustion, hallucinated citations, unapproved execution attempts. Those are the scenarios that actually matter for a product whose whole premise is trust."

**Q: "What bugs did you actually find?"**
> A: "A few meaningful ones — for example, early on, a sequence of separate approve-then-reject decisions could incorrectly close a run and strand an already-approved action so it could never execute. We caught that, wrote a regression test for it, and fixed it. That kind of thing is exactly what the testing process exists to catch."

---

## What to avoid saying

- Don't claim zero bugs ever existed — claim they were found and fixed, with evidence. That's more credible, not less.
- Don't rush the Undo click — it's one of the most memorable beats in the whole demo; let it register.
- If the Standing Decision list happens to be empty when you demo (fresh database), don't panic — just describe the mechanism clearly and note it activates after two repeated rejections; you don't have to prove it live if time is short.
