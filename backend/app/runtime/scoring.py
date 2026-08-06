"""Deterministic retrieval ranking (docs/04 RETRIEVE, no model call)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.core.config import Settings
from app.models.workspace import SourceItem
from app.runtime.io_models import StructuredGoal


@dataclass
class ScoreWeights:
    entity: float
    recency: float
    keyword: float
    participant: float
    thread: float

    @classmethod
    def from_settings(cls, settings: Settings) -> "ScoreWeights":
        return cls(
            entity=settings.praxis_score_entity_overlap,
            recency=settings.praxis_score_recency,
            keyword=settings.praxis_score_keyword,
            participant=settings.praxis_score_participant,
            thread=settings.praxis_score_thread,
        )


def _tokenize(text: str) -> set[str]:
    return {w.strip(".,!?'\"").lower() for w in text.split() if len(w) > 2}


def score_item(
    item: SourceItem,
    *,
    goal: StructuredGoal,
    entity_labels: set[str],
    window_days: int,
    continuing_thread_keys: set[str],
    weights: ScoreWeights,
    now: datetime | None = None,
) -> float:
    now = now or datetime.now(timezone.utc)
    occurred = datetime.fromisoformat(item.occurred_at)
    if occurred.tzinfo is None:
        occurred = occurred.replace(tzinfo=timezone.utc)
    age_days = abs((now - occurred).days)
    recency = max(0.0, 1.0 - age_days / max(1, window_days))

    haystack = f"{item.title} {item.body or ''}".lower()
    goal_keywords = set()
    for term in [goal.intent, *goal.subject_entities, *goal.deliverables]:
        goal_keywords |= _tokenize(term)
    keyword_hits = sum(1 for kw in goal_keywords if kw in haystack)
    keyword_match = min(1.0, keyword_hits / max(1, len(goal_keywords)))

    goal_terms_lower = {t.lower() for t in goal.subject_entities}
    entity_overlap = 1.0 if entity_labels & goal_terms_lower else 0.0

    participant_names = {p.get("name", "").lower() for p in (item.participants or [])}
    participant_overlap = 1.0 if participant_names & goal_terms_lower else 0.0

    thread_continuity = 1.0 if item.thread_key and item.thread_key in continuing_thread_keys else 0.0

    return (
        weights.entity * entity_overlap
        + weights.recency * recency
        + weights.keyword * keyword_match
        + weights.participant * participant_overlap
        + weights.thread * thread_continuity
    )
