import pytest

from app.core.config import get_settings
from app.repositories.memory_repository import StandingDecisionRepository
from app.repositories.user_repository import UserRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.runtime.io_models import StructuredGoal
from app.runtime.stages.retrieve import RetrieveStage
from app.runtime.state import RunState


@pytest.mark.asyncio
async def test_retrieve_reaches_document_via_graph_with_no_keyword_overlap(db_session):
    """The demo's core technical claim: a document sharing zero keywords with
    the goal still surfaces because it shares a project entity, reached by
    2-hop graph expansion (docs/04 RETRIEVE)."""
    user = UserRepository(db_session).create(email="u@example.com", display_name="U", password_hash="x")
    user_id = user.id
    repo = WorkspaceRepository(db_session)

    project = repo.get_or_create_entity(user_id=user_id, kind="project", label="Northwind", normalized_key="project:northwind")

    meeting = repo.create_item(
        user_id=user_id, connector="simulated", kind="event", external_id="evt-1",
        title="Northwind Q3 Review", body="Quarterly business review.",
        participants=[], occurred_at="2026-08-07T09:30:00+00:00", thread_key=None, meta={},
    )
    repo.link_item_entity(meeting.id, project.id)

    doc = repo.create_item(
        user_id=user_id, connector="simulated", kind="document", external_id="doc-1",
        title="Confidential Renewal Terms", body="Completely unrelated vocabulary with zero shared words.",
        participants=[], occurred_at="2026-08-01T09:00:00+00:00", thread_key=None, meta={},
    )
    repo.link_item_entity(doc.id, project.id)
    db_session.commit()

    settings = get_settings()
    standing_repo = StandingDecisionRepository(db_session)
    stage = RetrieveStage(repo, standing_repo, settings)

    state = RunState(run_id="r1", user_id=user_id, goal_text="Prepare for the Northwind review")
    state.structured_goal = StructuredGoal(
        intent="meeting_preparation", subject_entities=["Northwind"], deliverables=[], ambiguities=[],
    )

    result = await stage.run(state)

    retrieved_ids = {i.source_item_id for i in result.context.items}
    assert doc.id in retrieved_ids, "the graph-linked document must surface despite zero keyword overlap"
    assert meeting.id in retrieved_ids
