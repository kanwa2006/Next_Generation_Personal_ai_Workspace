from __future__ import annotations

from sqlalchemy import Float, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, new_id


class Claim(Base):
    __tablename__ = "claims"
    __table_args__ = (Index("ix_claims_run", "run_id"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="unverified")  # verified|unverified


class ClaimCitation(Base):
    __tablename__ = "claim_citations"

    claim_id: Mapped[str] = mapped_column(ForeignKey("claims.id", ondelete="CASCADE"), primary_key=True)
    source_item_id: Mapped[str] = mapped_column(
        ForeignKey("source_items.id", ondelete="CASCADE"), primary_key=True
    )
    excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)


class Action(Base):
    __tablename__ = "actions"
    __table_args__ = (Index("ix_actions_run", "run_id", "seq"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    reversibility: Mapped[str] = mapped_column(String, nullable=False)  # reversible|time_boxed|irreversible
    blast_radius: Mapped[dict] = mapped_column(JSON, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_inputs: Mapped[dict] = mapped_column(JSON, nullable=False)
    suppressed_by: Mapped[str | None] = mapped_column(
        ForeignKey("standing_decisions.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(String, nullable=False, default="proposed")


class ActionEvidence(Base):
    __tablename__ = "action_evidence"

    action_id: Mapped[str] = mapped_column(ForeignKey("actions.id", ondelete="CASCADE"), primary_key=True)
    source_item_id: Mapped[str] = mapped_column(
        ForeignKey("source_items.id", ondelete="CASCADE"), primary_key=True
    )
    excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
