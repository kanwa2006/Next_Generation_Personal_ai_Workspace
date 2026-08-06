"""Workspace business logic: seeding the demo workspace and computing the
Attention list. Attention is entirely deterministic — rules over the entity
graph and item metadata, never a model call (docs/02 §5.2, docs/06 §3)."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.connectors.simulated.fixtures.seed_data import build_seed_items
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.workspace_repository import WorkspaceRepository

_RELATION_BY_KIND_PAIR = {
    frozenset({"person", "project"}): "participates_in",
    frozenset({"person", "meeting"}): "participates_in",
    frozenset({"document", "project"}): "attached_to",
    frozenset({"meeting", "project"}): "participates_in",
    frozenset({"thread", "project"}): "mentions",
}

_COMMITMENT_PATTERN = re.compile(r"\bI'?ll\b.*\bby\b|\bby the end of\b", re.IGNORECASE)


class WorkspaceService:
    def __init__(self, db: Session) -> None:
        self._db = db
        self._repo = WorkspaceRepository(db)
        self._users = UserRepository(db)

    def seed_if_needed(self, user: User) -> None:
        if user.workspace_seeded:
            return
        for seed_item in build_seed_items():
            occurred_hour = seed_item.meta.get("start_hour", 9)
            occurred_minute = seed_item.meta.get("start_minute", 0)
            occurred_at = (
                datetime.now(timezone.utc)
                .replace(hour=occurred_hour, minute=occurred_minute, second=0, microsecond=0)
                + timedelta(days=seed_item.day_offset)
            ).isoformat()

            item = self._repo.create_item(
                user_id=user.id, connector="simulated", kind=seed_item.kind,
                external_id=seed_item.external_id, title=seed_item.title, body=seed_item.body,
                participants=seed_item.participants, occurred_at=occurred_at,
                thread_key=seed_item.thread_key, meta=seed_item.meta,
            )

            entities = []
            for se in seed_item.entities:
                entity = self._repo.get_or_create_entity(
                    user_id=user.id, kind=se.kind, label=se.label, normalized_key=se.normalized_key,
                )
                self._repo.link_item_entity(item.id, entity.id, se.role)
                entities.append(entity)

            for i, a in enumerate(entities):
                for b in entities[i + 1:]:
                    relation = _RELATION_BY_KIND_PAIR.get(frozenset({a.kind, b.kind}), "mentions")
                    self._repo.link_edge(a.id, b.id, relation)
                    self._repo.link_edge(b.id, a.id, relation)

        self._repo.commit()
        self._users.mark_seeded(user)

    def get_summary(self, user: User) -> dict:
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(days=21)
        items = self._repo.list_items_since(user.id, window_start)

        attention = self._compute_attention(user.id, items, now)
        source_counts = self._repo.count_by_kind(user.id)

        return {
            "greeting_name": user.display_name,
            "attention": attention,
            "in_flight": [],  # populated once /runs exists (Phase 3)
            "recent": [],
            "source_counts": source_counts,
        }

    def get_item(self, user_id: str, item_id: str):
        return self._repo.get_item(user_id, item_id)

    # -- deterministic attention rules ------------------------------------
    def _compute_attention(self, user_id: str, items: list, now: datetime) -> list[dict]:
        attention: list[dict] = []

        upcoming_meetings = [
            i for i in items
            if i.kind == "event" and i.meta and i.meta.get("agenda_open_item")
            and 0 <= (datetime.fromisoformat(i.occurred_at) - now).days <= 2
        ]
        for meeting in upcoming_meetings:
            attention.append({
                "id": f"attn-agenda-{meeting.id}",
                "severity": "high",
                "statement": f"{meeting.title} has an unresolved agenda item: {meeting.meta['agenda_open_item']}",
                "entity_ids": [e.id for e in self._repo.entities_for_item(meeting.id)],
                "suggested_goal": f"Prepare for {meeting.title}",
            })

        for meeting in upcoming_meetings:
            meeting_entities = self._repo.entities_for_item(meeting.id)
            project_entities = [e for e in meeting_entities if e.kind == "project"]
            for project in project_entities:
                # Two-hop: project -> documents attached to it, that were never shared.
                linked_items = self._repo.items_for_entity(project.id)
                for doc in linked_items:
                    if doc.kind == "document" and doc.meta and doc.meta.get("shared_with") == []:
                        attention.append({
                            "id": f"attn-share-{doc.id}",
                            "severity": "high",
                            "statement": f"{doc.title} exists but was never shared",
                            "entity_ids": [project.id],
                            "suggested_goal": f"Prepare for {meeting.title}",
                        })

        for item in items:
            if item.kind == "email" and item.body and _COMMITMENT_PATTERN.search(item.body):
                age_days = (now - datetime.fromisoformat(item.occurred_at)).days
                if age_days >= 5:
                    same_thread_later = [
                        j for j in items
                        if j.thread_key == item.thread_key and j.id != item.id
                        and datetime.fromisoformat(j.occurred_at) > datetime.fromisoformat(item.occurred_at)
                    ]
                    if not same_thread_later:
                        attention.append({
                            "id": f"attn-commitment-{item.id}",
                            "severity": "high",
                            "statement": f"A commitment in \"{item.title}\" is {age_days} days old and unfulfilled",
                            "entity_ids": [e.id for e in self._repo.entities_for_item(item.id)],
                            "suggested_goal": "Follow up on my open commitments",
                        })

        seen_ids = set()
        deduped = []
        for a in attention:
            if a["id"] not in seen_ids:
                seen_ids.add(a["id"])
                deduped.append(a)
        return deduped[:5]
