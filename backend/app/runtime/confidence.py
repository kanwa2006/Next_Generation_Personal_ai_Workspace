"""Computed confidence (ADR-012). Never model-reported — a model asked to
rate its own certainty produces a plausible-looking number with no relation
to accuracy. citation_validity_rate means a plan built on hallucinated
sources mathematically cannot present as confident."""
from __future__ import annotations

from datetime import datetime, timezone

from app.core.config import Settings


def recency_score(newest_source_iso: str | None, *, half_life_days: float = 14.0) -> float:
    if newest_source_iso is None:
        return 0.0
    newest = datetime.fromisoformat(newest_source_iso)
    if newest.tzinfo is None:
        newest = newest.replace(tzinfo=timezone.utc)
    age_days = max(0.0, (datetime.now(timezone.utc) - newest).total_seconds() / 86400)
    return max(0.0, 1.0 - age_days / (half_life_days * 2))


def compute_confidence(
    *,
    distinct_valid_sources: int,
    newest_source_iso: str | None,
    citation_validity_rate: float,
    standing_conflict: bool,
    settings: Settings,
) -> tuple[float, dict]:
    source_component = min(1.0, distinct_valid_sources / 3)
    recency_component = recency_score(newest_source_iso)
    standing_component = 1.0 if not standing_conflict else 0.4

    confidence = (
        settings.praxis_confidence_weight_sources * source_component
        + settings.praxis_confidence_weight_recency * recency_component
        + settings.praxis_confidence_weight_validity * citation_validity_rate
        + settings.praxis_confidence_weight_standing * standing_component
    )
    inputs = {
        "distinct_valid_sources": distinct_valid_sources,
        "recency": round(recency_component, 3),
        "citation_validity_rate": round(citation_validity_rate, 3),
        "standing_conflict": standing_conflict,
    }
    return round(min(1.0, confidence), 3), inputs
