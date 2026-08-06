"""Structured-output schemas for the three model-calling stages (ADR-002,
ADR-012). Every prompt requests JSON conforming to one of these — no
free-form prose parsing, ever (CLAUDE.md §11)."""
from __future__ import annotations

from pydantic import BaseModel, Field


class StructuredGoal(BaseModel):
    intent: str = Field(description="One short phrase naming what the user wants accomplished")
    subject_entities: list[str] = Field(description="Names of people, projects, or things the goal refers to")
    deliverables: list[str] = Field(description="Concrete things the user wants to exist/happen by the end")
    ambiguities: list[str] = Field(default_factory=list, description="What was unclear or assumed")


class DraftClaim(BaseModel):
    text: str = Field(description="One factual sentence for the brief")
    source_item_ids: list[str] = Field(description="IDs of source items that support this claim, from the provided context")


_PAYLOAD_SCHEMA_HINT = {
    "properties": {
        "to": {"type": "array", "items": {"type": "string"}, "description": "Recipient identifiers, for send_email/share_document"},
        "subject": {"type": "string", "description": "Email subject, for send_email"},
        "body": {"type": "string", "description": "Drafted email or note body text, for send_email/create_note/create_task"},
        "title": {"type": "string", "description": "Title, for create_event/update_event/create_note/create_task"},
        "start": {"type": "string", "description": "ISO start time, for create_event/update_event"},
        "end": {"type": "string", "description": "ISO end time, for create_event/update_event"},
        "attendees": {"type": "array", "items": {"type": "string"}, "description": "Attendee identifiers, for create_event/update_event"},
        "attach_document_id": {"type": "string", "description": "Source item id of the document to share, for share_document"},
        "due": {"type": "string", "description": "ISO due date, for create_task"},
    },
}


class DraftAction(BaseModel):
    kind: str = Field(description="One of the connector's supported action kinds")
    title: str = Field(description="One line, imperative, describing the action")
    rationale: str = Field(description="Why this action is proposed, referencing evidence")
    payload: dict = Field(
        description=(
            "Connector-executable payload — MUST be populated with the fields relevant "
            "to this action's kind (e.g. to/subject/body for send_email), never left empty"
        ),
        json_schema_extra=_PAYLOAD_SCHEMA_HINT,
    )
    source_item_ids: list[str] = Field(description="IDs of source items supporting the rationale")


class DraftPlan(BaseModel):
    claims: list[DraftClaim]
    actions: list[DraftAction]
    assumptions: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    # UX hotfix: the narrative brief the user reads BEFORE any approval
    # decision — this is the "useful AI assistance" the user receives up
    # front, independent of whether they approve a single action.
    executive_summary: str = Field(
        default="", description="2-4 sentences: what's going on and what this plan accomplishes, written for someone who has 10 seconds"
    )
    key_insights: list[str] = Field(default_factory=list, description="The most important things discovered, as short standalone sentences")
    suggested_priorities: list[str] = Field(default_factory=list, description="What the user should focus on first, in order")
    recommendations: list[str] = Field(default_factory=list, description="Concrete next-step suggestions, including ones with no proposed action attached")
    open_questions: list[str] = Field(default_factory=list, description="Things Praxis could not determine and the user may need to clarify")


class LearnPhrasing(BaseModel):
    statement: str = Field(description="One plain-English sentence offering a standing rule, phrased as a yes/no question")
