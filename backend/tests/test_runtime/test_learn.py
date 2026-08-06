"""LearnStage — pattern detection is deterministic; the model only phrases
the rule (ADR-005). Regression coverage for a live-discovered bug: the
model-phrasing prompt must unambiguously say the rule is a SUPPRESSION,
or the model can invert the question's meaning ("always allow X?" for a
rule that actually stops X) — see learn.py and prompts/learn_v1.py."""
import json

import pytest

from app.core.config import get_settings
from app.repositories.decision_repository import DecisionRepository
from app.repositories.memory_repository import StandingDecisionRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.run_repository import RunRepository
from app.repositories.user_repository import UserRepository
from app.runtime.stages.learn import LearnStage
from tests.fakes import FakeLLMProvider


def _reject_twice(db_session, user_id: str, run_id: str, kind: str):
    plan_repo = PlanRepository(db_session)
    decision_repo = DecisionRepository(db_session)
    for i in range(2):
        action = plan_repo.add_action(
            run_id=run_id, seq=i, kind=kind, title="t", rationale="r",
            payload={}, reversibility="reversible", blast_radius={"touches": [], "preserves": []},
            confidence=0.5, confidence_inputs={}, status="rejected",
        )
        decision_repo.record(
            action_id=action.id, run_id=run_id, verdict="reject",
            reason_chip=None, original_payload=None, final_payload=None, evidence_snapshot=[],
        )
    db_session.commit()


@pytest.mark.asyncio
async def test_learn_prompt_tells_the_model_the_pattern_is_a_rejection(db_session):
    """The exact bug found live: without this, the model has no signal for
    which direction to phrase the question and can produce an inverted,
    trust-breaking statement."""
    user = UserRepository(db_session).create(email="learn@example.com", display_name="L", password_hash="x")
    run = RunRepository(db_session).create(user_id=user.id, goal_text="goal")
    db_session.commit()
    _reject_twice(db_session, user.id, run.id, "create_note")

    provider = FakeLLMProvider({"default": json.dumps({"statement": "Stop proposing create note actions?"})})
    stage = LearnStage(
        DecisionRepository(db_session), StandingDecisionRepository(db_session),
        RunRepository(db_session), provider, get_settings(),
    )

    await stage.maybe_offer(user.id, run.id, {"create_note"})

    assert len(provider.calls) == 1
    sent_payload = json.loads(provider.calls[0]["messages"][-1]["content"])
    assert "REJECTED" in sent_payload["pattern"]
    assert "STOP" in sent_payload["rule_effect"].upper()
    assert "suppress" in sent_payload["rule_effect"].lower()


@pytest.mark.asyncio
async def test_learn_offer_effect_is_always_suppress(db_session):
    user = UserRepository(db_session).create(email="learn2@example.com", display_name="L2", password_hash="x")
    run = RunRepository(db_session).create(user_id=user.id, goal_text="goal")
    db_session.commit()
    _reject_twice(db_session, user.id, run.id, "create_task")

    provider = FakeLLMProvider({"default": json.dumps({"statement": "Stop proposing task creation?"})})
    stage = LearnStage(
        DecisionRepository(db_session), StandingDecisionRepository(db_session),
        RunRepository(db_session), provider, get_settings(),
    )
    await stage.maybe_offer(user.id, run.id, {"create_task"})

    updated_run = RunRepository(db_session).get(user.id, run.id)
    assert updated_run.learn_offer["effect"] == "suppress"


@pytest.mark.asyncio
async def test_learn_falls_back_to_template_on_provider_failure(db_session):
    """Learning is never load-bearing (docs/04 §7) — a provider failure must
    still produce a usable (correctly-directioned) offer, not crash the run."""
    class FailingProvider:
        async def complete(self, **kwargs):
            raise RuntimeError("provider down")

        async def probe(self):
            return {}

    user = UserRepository(db_session).create(email="learn3@example.com", display_name="L3", password_hash="x")
    run = RunRepository(db_session).create(user_id=user.id, goal_text="goal")
    db_session.commit()
    _reject_twice(db_session, user.id, run.id, "share_document")

    stage = LearnStage(
        DecisionRepository(db_session), StandingDecisionRepository(db_session),
        RunRepository(db_session), FailingProvider(), get_settings(),
    )
    await stage.maybe_offer(user.id, run.id, {"share_document"})

    updated_run = RunRepository(db_session).get(user.id, run.id)
    assert "Stop proposing" in updated_run.learn_offer["statement"]
