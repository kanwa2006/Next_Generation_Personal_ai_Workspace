"""RETRIEVE ⚙ — deterministic context assembly. No model call (docs/04).

The entity graph is where "cross-application intelligence" actually comes
from: a document reachable only because it shares a project entity with the
goal's subject, with zero keyword overlap, still surfaces here."""
from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone

from app.core.config import Settings
from app.repositories.memory_repository import StandingDecisionRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.runtime.scoring import ScoreWeights, score_item
from app.runtime.state import ContextBundle, ContextItem, RunState, StageDiagnostic


class RetrieveStage:
    def __init__(self, workspace_repo: WorkspaceRepository, standing_repo: StandingDecisionRepository, settings: Settings) -> None:
        self._workspace = workspace_repo
        self._standing = standing_repo
        self._settings = settings

    async def run(self, state: RunState) -> RunState:
        t0 = time.monotonic()
        goal = state.structured_goal
        assert goal is not None, "RetrieveStage requires InterpretStage to have run first"

        now = datetime.now(timezone.utc)
        window_start = now - timedelta(days=self._settings.praxis_retrieval_window_days)
        candidates = self._workspace.list_items_since(state.user_id, window_start)

        goal_terms_lower = {t.lower() for t in goal.subject_entities}
        matched_entities = [
            e for item in candidates for e in self._workspace.entities_for_item(item.id)
            if e.label.lower() in goal_terms_lower or any(t in e.label.lower() for t in goal_terms_lower)
        ]
        # 2-hop graph expansion: the reason a document with no keyword
        # overlap can still surface (docs/04 RETRIEVE).
        expanded_entity_ids = {e.id for e in matched_entities}
        for e in matched_entities:
            for edge in self._workspace.edges_from(e.id):
                expanded_entity_ids.add(edge.dst_entity_id)

        graph_item_ids: set[str] = set()
        for entity_id in expanded_entity_ids:
            for item in self._workspace.items_for_entity(entity_id):
                graph_item_ids.add(item.id)

        weights = ScoreWeights.from_settings(self._settings)
        entity_labels_cache: dict[str, set[str]] = {}

        def labels_for(item) -> set[str]:
            if item.id not in entity_labels_cache:
                entity_labels_cache[item.id] = {e.label.lower() for e in self._workspace.entities_for_item(item.id)}
            return entity_labels_cache[item.id]

        scored = []
        for item in candidates:
            boost = 0.15 if item.id in graph_item_ids else 0.0
            s = score_item(
                item, goal=goal, entity_labels=labels_for(item),
                window_days=self._settings.praxis_retrieval_window_days,
                continuing_thread_keys=set(), weights=weights,
            ) + boost
            scored.append((s, item))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        top_k = scored[: self._settings.praxis_retrieval_top_k]

        char_budget = self._settings.praxis_context_char_budget
        used_chars = 0
        context_items: list[ContextItem] = []
        for score, item in top_k:
            excerpt = (item.body or item.title)[:280]
            if used_chars + len(excerpt) > char_budget:
                break
            used_chars += len(excerpt)
            context_items.append(ContextItem(
                source_item_id=item.id, kind=item.kind, title=item.title, excerpt=excerpt,
                score=round(score, 3), occurred_at=item.occurred_at,
            ))

        standing = self._standing.list_active(state.user_id)
        state.context = ContextBundle(
            items=context_items,
            standing_decisions=[
                {"id": sd.id, "statement": sd.statement, "applies_to_kind": sd.applies_to_kind, "condition": sd.condition}
                for sd in standing
            ],
            source_counts=self._workspace.count_by_kind(state.user_id),
        )
        state.diagnostics.append(StageDiagnostic(
            stage="retrieve", duration_ms=(time.monotonic() - t0) * 1000,
            detail={"candidates": len(candidates), "selected": len(context_items)},
        ))
        return state
