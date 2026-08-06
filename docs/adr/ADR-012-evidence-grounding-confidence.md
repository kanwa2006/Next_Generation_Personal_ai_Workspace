# ADR-012 — Citation grounding as a hard gate; confidence computed, not reported

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Runtime Engineer
**This is our strongest technical-architecture argument.**

## Context
The brief requires an "Evidence Panel" showing reason, evidence, confidence, risk, and undo for every
recommendation. It does not say what happens when the model cites something that does not exist, or where the
confidence number comes from.

Both gaps are fatal to a trust-centred product. "Every recommendation includes evidence" without enforcement is a
hope, and a confidence score with no defined source is theatre.

## Decision

### 1. GROUND — a deterministic stage between PLAN and AWAIT_APPROVAL

Executed in order, with no model involvement:

1. **Citation resolution.** Every `source_item_id` the Planner emitted must exist **and** have been present in the
   retrieved context bundle. Unresolvable citations are stripped.
2. **Claim demotion.** A claim left with zero valid citations becomes `unverified` — rendered greyed and marked,
   **never silently deleted**.
3. **Action validation.** Actions naming a kind the connector does not support are dropped and logged.
4. **Reversibility annotation** from the connector capability manifest.
5. **Blast radius** computed from the action payload's entity references.
6. **Standing-decision filter**, with the suppression stated in the Brief.
7. **Confidence computation.**

If **zero** claims survive, the run fails honestly rather than presenting a groundless brief.

### 2. Confidence is computed, never model-reported

```
confidence =
      0.35 · min(1, distinct_valid_sources / 3)
    + 0.25 · recency_score(newest_cited_source)
    + 0.25 · citation_validity_rate
    + 0.15 · (1 if no standing-decision conflict else 0.4)
```

Weights live in config. `confidence_inputs` is stored alongside the score, and the UI links the number to the
formula. Below `PRAXIS_CONFIDENCE_FLOOR` (default 0.45) an action is shown but cannot be bulk-approved.

## Alternatives considered

| Option | Why rejected |
|---|---|
| **Ask the model for a confidence score** | Uncalibrated. A model asked to rate its own certainty produces a plausible-looking number with no relationship to accuracy. Displaying it under the word "Confidence" is worse than showing nothing, because it *looks* like measurement. |
| Trust the model's citations without checking | The entire trust story becomes a promise. One hallucinated citation discovered by a judge would end the demo's credibility. |
| Silently drop unverifiable claims | Hides the system's uncertainty. Admitting the limit **is** the trust feature. |
| Log-probability-based confidence | Not exposed by the API, and token likelihood is not claim correctness. |
| A model-based verifier ("check your own work") | A fourth model call, more latency, more quota — to get a *probabilistic* check where a deterministic one is available. Strictly worse. |
| Show no confidence at all | Loses a genuine signal, and the user gets no help prioritising which cards to read carefully. |

## Trade-offs
- **Gain:** hallucination becomes a **rendered UI state** rather than a risk. `citation_validity_rate` in the formula
  means a plan built on invented sources **mathematically cannot** present as confident.
- **Gain:** deterministic, so identical inputs give an identical score. Testable and explainable.
- **Gain:** the demo has a concrete answer to "how do you stop it hallucinating?" — a check, not a promise.
- **Cost:** the Brief may look sparse if the model under-cites. Mitigated by tuning against seeded fixtures in P6,
  and by showing `unverified` claims greyed rather than dropping them.
- **Cost:** the formula's weights are judgement calls. Made explicit and configurable rather than hidden.

## Consequences
- The PLAN prompt requires `source_item_ids[]` on every claim, enforced by the output schema.
- `claims.status` is written by GROUND, **never by the model**.
- `claim_citations` rows exist only for citations that resolved. A claim with no rows renders as `unverified`.
- `confidence_inputs` is persisted so the UI can explain a score months later, from the Ledger.
- Grounding thresholds are tuned in P6, before the Run surface is built.

## Future
`recency_score` could learn a decay curve per user. Any such change must keep the formula displayable — a
confidence score the user cannot interrogate is one we should not show.
