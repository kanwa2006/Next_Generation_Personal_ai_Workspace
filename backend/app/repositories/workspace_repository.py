"""All database access for source_items / entities / graph edges."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.workspace import Entity, EntityEdge, ItemEntity, SourceItem


class WorkspaceRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    # -- source items ---------------------------------------------------
    def create_item(self, **fields) -> SourceItem:
        item = SourceItem(**fields)
        self._db.add(item)
        self._db.flush()
        return item

    def list_items_since(self, user_id: str, since: datetime, kinds: list[str] | None = None) -> list[SourceItem]:
        stmt = select(SourceItem).where(SourceItem.user_id == user_id, SourceItem.occurred_at >= since.isoformat())
        if kinds:
            stmt = stmt.where(SourceItem.kind.in_(kinds))
        stmt = stmt.order_by(SourceItem.occurred_at.desc())
        return list(self._db.scalars(stmt))

    def get_item(self, user_id: str, item_id: str) -> SourceItem | None:
        stmt = select(SourceItem).where(SourceItem.user_id == user_id, SourceItem.id == item_id)
        return self._db.scalar(stmt)

    def count_by_kind(self, user_id: str) -> dict[str, int]:
        stmt = select(SourceItem.kind, SourceItem.id).where(SourceItem.user_id == user_id)
        counts: dict[str, int] = {}
        for kind, _id in self._db.execute(stmt):
            counts[kind] = counts.get(kind, 0) + 1
        return counts

    def has_any_items(self, user_id: str) -> bool:
        stmt = select(SourceItem.id).where(SourceItem.user_id == user_id).limit(1)
        return self._db.scalar(stmt) is not None

    # -- entities & graph -------------------------------------------------
    def create_entity(self, **fields) -> Entity:
        entity = Entity(**fields)
        self._db.add(entity)
        self._db.flush()
        return entity

    def get_or_create_entity(self, *, user_id: str, kind: str, label: str, normalized_key: str, meta: dict | None = None) -> Entity:
        stmt = select(Entity).where(
            Entity.user_id == user_id, Entity.kind == kind, Entity.normalized_key == normalized_key
        )
        existing = self._db.scalar(stmt)
        if existing:
            return existing
        return self.create_entity(user_id=user_id, kind=kind, label=label, normalized_key=normalized_key, meta=meta or {})

    def link_item_entity(self, source_item_id: str, entity_id: str, role: str = "mentions") -> None:
        exists = self._db.get(ItemEntity, (source_item_id, entity_id, role))
        if exists is None:
            self._db.add(ItemEntity(source_item_id=source_item_id, entity_id=entity_id, role=role))
            self._db.flush()

    def link_edge(self, src_entity_id: str, dst_entity_id: str, relation: str, weight: float = 1.0) -> None:
        exists = self._db.get(EntityEdge, (src_entity_id, dst_entity_id, relation))
        if exists is None:
            self._db.add(EntityEdge(src_entity_id=src_entity_id, dst_entity_id=dst_entity_id, relation=relation, weight=weight))
            self._db.flush()

    def entities_for_item(self, source_item_id: str) -> list[Entity]:
        stmt = (
            select(Entity)
            .join(ItemEntity, ItemEntity.entity_id == Entity.id)
            .where(ItemEntity.source_item_id == source_item_id)
        )
        return list(self._db.scalars(stmt))

    def items_for_entity(self, entity_id: str) -> list[SourceItem]:
        stmt = (
            select(SourceItem)
            .join(ItemEntity, ItemEntity.source_item_id == SourceItem.id)
            .where(ItemEntity.entity_id == entity_id)
        )
        return list(self._db.scalars(stmt))

    def edges_from(self, entity_id: str) -> list[EntityEdge]:
        stmt = select(EntityEdge).where(EntityEdge.src_entity_id == entity_id)
        return list(self._db.scalars(stmt))

    def commit(self) -> None:
        self._db.commit()
