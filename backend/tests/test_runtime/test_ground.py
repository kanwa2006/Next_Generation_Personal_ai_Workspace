import pytest

from app.connectors.simulated.connector import SimulatedConnector
from app.core.config import get_settings
from app.repositories.plan_repository import PlanRepository
from app.repositories.run_repository import RunRepository
from app.repositories.user_repository import UserRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.runtime.io_models import DraftAction, DraftClaim, DraftPlan, StructuredGoal
from app.runtime.stages.ground import GroundStage
from app.runtime.state import ContextBundle, ContextItem, RunState, Stage


def _make_run_and_context(db_session, email="u@example.com"):
    user = UserRepository(db_session).create(email=email, display_name="U", password_hash="x")
    user_id = user.id
    run = RunRepository(db_session).create(user_id=user_id, goal_text="Prepare for the Northwind review")
    workspace = WorkspaceRepository(db_session)
    real_item = workspace.create_item(
        user_id=user_id, connector="simulated", kind="email", external_id="mail-1",
        title="Re: Q3 commercials", body="I'll get you revised pricing by end of week.",
        participants=[], occurred_at="2026-07-28T09:00:00+00:00", thread_key="t1", meta={},
    )
    db_session.commit()
    context = ContextBundle(items=[
        ContextItem(source_item_id=real_item.id, kind="email", title=real_item.title, excerpt=real_item.body, score=1.0, occurred_at=real_item.occurred_at),
    ])
    return run, context, real_item


@pytest.mark.asyncio
async def test_ground_marks_valid_citation_as_verified(db_session):
    run, context, real_item = _make_run_and_context(db_session)
    state = RunState(run_id=run.id, user_id="u1", goal_text=run.goal_text)
    state.structured_goal = StructuredGoal(intent="x", subject_entities=[], deliverables=[], ambiguities=[])
    state.context = context
    state.draft_plan = DraftPlan(
        claims=[DraftClaim(text="Real claim", source_item_ids=[real_item.id])], actions=[],
    )

    result = await GroundStage(PlanRepository(db_session), SimulatedConnector("Demo"), get_settings()).run(state)

    claims = PlanRepository(db_session).claims_for_run(run.id)
    assert len(claims) == 1
    assert claims[0].status == "verified"
    assert result.stage == Stage.AWAIT_APPROVAL


@pytest.mark.asyncio
async def test_ground_demotes_hallucinated_citation_to_unverified_not_dropped(db_session):
    run, context, _real_item = _make_run_and_context(db_session)
    state = RunState(run_id=run.id, user_id="u1", goal_text=run.goal_text)
    state.structured_goal = StructuredGoal(intent="x", subject_entities=[], deliverables=[], ambiguities=[])
    state.context = context
    state.draft_plan = DraftPlan(
        claims=[
            DraftClaim(text="Real claim", source_item_ids=[_real_item.id]),
            DraftClaim(text="Invented claim", source_item_ids=["item-that-does-not-exist"]),
        ],
        actions=[],
    )

    await GroundStage(PlanRepository(db_session), SimulatedConnector("Demo"), get_settings()).run(state)

    claims = {c.text: c.status for c in PlanRepository(db_session).claims_for_run(run.id)}
    assert claims["Real claim"] == "verified"
    assert claims["Invented claim"] == "unverified"  # never silently dropped


@pytest.mark.asyncio
async def test_ground_fails_run_when_zero_claims_survive(db_session):
    run, context, _real_item = _make_run_and_context(db_session)
    state = RunState(run_id=run.id, user_id="u1", goal_text=run.goal_text)
    state.structured_goal = StructuredGoal(intent="x", subject_entities=[], deliverables=[], ambiguities=[])
    state.context = context
    state.draft_plan = DraftPlan(
        claims=[DraftClaim(text="Fabricated claim", source_item_ids=["nonexistent"])], actions=[],
    )

    result = await GroundStage(PlanRepository(db_session), SimulatedConnector("Demo"), get_settings()).run(state)

    assert result.stage == Stage.FAILED
    assert result.failure_code == "GROUNDING_FAILED"


@pytest.mark.asyncio
async def test_ground_computes_reversibility_from_connector_never_from_model(db_session):
    run, context, real_item = _make_run_and_context(db_session)
    state = RunState(run_id=run.id, user_id="u1", goal_text=run.goal_text)
    state.structured_goal = StructuredGoal(intent="x", subject_entities=[], deliverables=[], ambiguities=[])
    state.context = context
    state.draft_plan = DraftPlan(
        claims=[],
        actions=[DraftAction(
            kind="send_email", title="Send pricing", rationale="follow up",
            payload={"to": ["ravi@example.com"], "subject": "Pricing"},
            source_item_ids=[real_item.id],
        )],
    )

    await GroundStage(PlanRepository(db_session), SimulatedConnector("Demo"), get_settings()).run(state)

    actions = PlanRepository(db_session).actions_for_run(run.id)
    assert len(actions) == 1
    assert actions[0].reversibility == "time_boxed"  # from SimulatedConnector's capability manifest
    assert 0.0 <= actions[0].confidence <= 1.0
    assert actions[0].blast_radius["touches"]
