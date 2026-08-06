"""LEARN 🧠→👤 — convert a repeated correction into a rule the user can read
and delete (ADR-005). Pattern detection is deterministic; the model only
phrases the rule in English. At most one offer per run, ever."""
from __future__ import annotations

import json

from app.core.config import Settings
from app.ports.llm import LLMProvider
from app.repositories.decision_repository import DecisionRepository
from app.repositories.memory_repository import StandingDecisionRepository
from app.repositories.run_repository import RunRepository
from app.runtime.io_models import LearnPhrasing
from app.runtime.prompts.learn_v1 import SYSTEM_PROMPT


def _infer_condition(actions: list) -> dict:
    hours = [a.payload.get("start_hour") for a in actions if isinstance(a.payload, dict) and a.payload.get("start_hour") is not None]
    if hours and all(h >= 18 for h in hours):
        return {"field": "start_hour", "operator": "gte", "value": 18}
    return {}


def _template_statement(kind: str, condition: dict) -> str:
    suffix = " after 18:00" if condition.get("value") == 18 and condition.get("field") == "start_hour" else ""
    verb = kind.replace("_", " ")
    return f"Stop proposing {verb} actions{suffix}?"


class LearnStage:
    def __init__(
        self,
        decision_repo: DecisionRepository,
        standing_repo: StandingDecisionRepository,
        run_repo: RunRepository,
        provider: LLMProvider,
        settings: Settings,
    ) -> None:
        self._decisions = decision_repo
        self._standing = standing_repo
        self._runs = run_repo
        self._provider = provider
        self._settings = settings

    async def maybe_offer(self, user_id: str, run_id: str, decided_kinds: set[str]) -> None:
        threshold = self._settings.praxis_standing_decision_threshold
        for kind in decided_kinds:
            if self._standing.active_for_kind(user_id, kind):
                continue  # a rule already covers this pattern — never ask twice

            pairs = self._decisions.recent_decisions_for_kind(user_id, kind, limit=threshold)
            if len(pairs) < threshold:
                continue
            verdicts = {d.verdict for d, _a in pairs}
            if verdicts != {"reject"}:
                continue  # only repeated rejections trigger a suppression offer

            condition = _infer_condition([a for _d, a in pairs])
            statement = await self._phrase(kind, condition, evidence_count=len(pairs))

            run = self._runs.get(user_id, run_id)
            if run is None:
                return
            run.learn_offer = {
                "statement": statement,
                "applies_to_kind": kind,
                "condition": condition,
                "effect": "suppress",
                "evidence_count": len(pairs),
            }
            self._runs.save(run)
            return  # at most one offer per run

    async def _phrase(self, kind: str, condition: dict, *, evidence_count: int) -> str:
        try:
            completion = await self._provider.complete(
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": json.dumps({
                    # Every offer LEARN currently produces is a suppression
                    # (verdicts == {"reject"} is the only trigger, above).
                    # The prompt must say so explicitly and unambiguously —
                    # otherwise the model has no signal for which direction
                    # to phrase the question, and a wrongly-inverted question
                    # ("always allow X?" for a rule that suppresses X) breaks
                    # the exact trust guarantee this feature exists for.
                    "pattern": f"The user has REJECTED {kind} actions {evidence_count} times in a row.",
                    "action_kind": kind,
                    "condition": condition,
                    "rule_effect": "STOP proposing this action kind in future (a suppression rule)",
                })}],
                schema=LearnPhrasing.model_json_schema(),
                tier="fast",
            )
            data = json.loads(completion.text)
            return LearnPhrasing.model_validate(data).statement
        except Exception:  # noqa: BLE001 — learning is never load-bearing (docs/04 §7)
            return _template_statement(kind, condition)
