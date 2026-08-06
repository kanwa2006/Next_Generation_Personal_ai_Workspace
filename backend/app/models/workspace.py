from __future__ import annotations

from sqlalchemy import Float, ForeignKey, Index, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, new_id, utcnow_iso


class SourceItem(Base):
    __tablename__ = "source_items"
    __table_args__ = (
        Index("ix_source_items_user_occurred", "user_id", "occurred_at"),
        Index("ix_source_items_user_kind", "user_id", "kind"),
        Index("ix_source_items_thread", "thread_key"),
        UniqueConstraint("user_id", "connector", "external_id", name="uq_source_items_external"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    connector: Mapped[str] = mapped_column(String, nullable=False)
    kind: Mapped[str] = mapped_column(String, nullable=False)  # email|event|document|note|task
    external_id: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    participants: Mapped[list | None] = mapped_column(JSON, nullable=True)
    occurred_at: Mapped[str] = mapped_column(String, nullable=False)
    thread_key: Mapped[str | None] = mapped_column(String, nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[str] = mapped_column(String, default=utcnow_iso)


class Entity(Base):
    __tablename__ = "entities"
    __table_args__ = (
        UniqueConstraint("user_id", "kind", "normalized_key", name="uq_entities_key"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[str] = mapped_column(String, nullable=False)  # person|project|document|thread|meeting
    label: Mapped[str] = mapped_column(String, nullable=False)
    normalized_key: Mapped[str] = mapped_column(String, nullable=False)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ItemEntity(Base):
    __tablename__ = "item_entities"
    __table_args__ = (
        Index("ix_item_entities_entity", "entity_id"),
        Index("ix_item_entities_item", "source_item_id"),
    )

    source_item_id: Mapped[str] = mapped_column(
        ForeignKey("source_items.id", ondelete="CASCADE"), primary_key=True
    )
    entity_id: Mapped[str] = mapped_column(ForeignKey("entities.id", ondelete="CASCADE"), primary_key=True)
    role: Mapped[str] = mapped_column(String, primary_key=True, default="mentions")


class EntityEdge(Base):
    __tablename__ = "entity_edges"
    __table_args__ = (
        Index("ix_entity_edges_src", "src_entity_id"),
    )

    src_entity_id: Mapped[str] = mapped_column(
        ForeignKey("entities.id", ondelete="CASCADE"), primary_key=True
    )
    dst_entity_id: Mapped[str] = mapped_column(
        ForeignKey("entities.id", ondelete="CASCADE"), primary_key=True
    )
    relation: Mapped[str] = mapped_column(String, primary_key=True)  # participates_in|owns|mentions|depends_on|attached_to
    weight: Mapped[float] = mapped_column(Float, default=1.0)
