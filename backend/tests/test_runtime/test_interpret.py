import json

import pytest

from app.runtime.io_models import StructuredGoal
from app.runtime.stages.interpret import InterpretStage
from app.runtime.state import RunState
from tests.fakes import FakeLLMProvider


@pytest.mark.asyncio
async def test_interpret_parses_structured_output():
    goal_json = json.dumps({
        "intent": "meeting_preparation",
        "subject_entities": ["Northwind"],
        "deliverables": ["agenda"],
        "ambiguities": [],
    })
    provider = FakeLLMProvider({"default": goal_json})
    state = RunState(run_id="r1", user_id="u1", goal_text="Prepare for the Northwind review")

    result = await InterpretStage(provider).run(state)

    assert result.structured_goal is not None
    assert result.structured_goal.intent == "meeting_preparation"
    assert "Northwind" in result.structured_goal.subject_entities
    assert len(result.diagnostics) == 1
    assert result.diagnostics[0].model == "fake-model"


@pytest.mark.asyncio
async def test_interpret_falls_back_to_keywords_when_provider_fails():
    class FailingProvider:
        async def complete(self, **kwargs):
            raise RuntimeError("provider unavailable")

        async def probe(self):
            return {}

    state = RunState(run_id="r1", user_id="u1", goal_text="Prepare for tomorrow's Northwind review")
    result = await InterpretStage(FailingProvider()).run(state)

    assert isinstance(result.structured_goal, StructuredGoal)
    assert result.structured_goal.ambiguities  # honest about the degraded interpretation
    assert result.diagnostics[0].detail.get("fallback") is True
