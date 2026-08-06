from __future__ import annotations

from sqlalchemy import Float, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, new_id, utcnow_iso


class Memory(Base):
    __tablename__ = "memories"
    __table_args__ = (
        UniqueConstraint("user_id", "kind", "key", name="uq_memories_key"),
        Index("ix_memories_user_kind", "user_id", "kind"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[str] = mapped_column(String, nullable=False)  # project|contact|preference|style|fact
    key: Mapped[str] = mapped_column(String, nullable=False)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    source_run_id: Mapped[str | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    created_at: Mapped[str] = mapped_column(String, default=utcnow_iso)
    last_used_at: Mapped[str | None] = mapped_column(String, nullable=True)
    revoked_at: Mapped[str | None] = mapped_column(String, nullable=True)


class StandingDecision(Base):
    __tablename__ = "standing_decisions"
    __table_args__ = (
        Index("ix_standing_decisions_user_kind", "user_id", "applies_to_kind"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    applies_to_kind: Mapped[str] = mapped_column(String, nullable=False)  # action kind, or "*"
    condition: Mapped[dict] = mapped_column(JSON, nullable=False)
    effect: Mapped[str] = mapped_column(String, nullable=False)  # suppress|require_individual_approval|prefer
    source_run_id: Mapped[str | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    evidence_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[str] = mapped_column(String, default=utcnow_iso)
    revoked_at: Mapped[str | None] = mapped_column(String, nullable=True)
