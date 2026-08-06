from __future__ import annotations

from sqlalchemy import ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, new_id, utcnow_iso


class Decision(Base):
    """Append-only. No update/delete path exists anywhere in the repository layer."""
    __tablename__ = "decisions"
    __table_args__ = (
        Index("ix_decisions_run", "run_id"),
        Index("ix_decisions_action", "action_id"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    action_id: Mapped[str] = mapped_column(ForeignKey("actions.id", ondelete="CASCADE"), nullable=False)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)
    verdict: Mapped[str] = mapped_column(String, nullable=False)  # approve|reject|modify|defer
    reason_chip: Mapped[str | None] = mapped_column(String, nullable=True)
    original_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    final_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    evidence_snapshot: Mapped[dict] = mapped_column(JSON, nullable=False)
    decided_at: Mapped[str] = mapped_column(String, default=utcnow_iso)


class Execution(Base):
    """Append-only. Written before and after the connector call (ADR-008)."""
    __tablename__ = "executions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    action_id: Mapped[str] = mapped_column(ForeignKey("actions.id", ondelete="CASCADE"), nullable=False)
    attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String, nullable=False)  # running|done|failed|undone
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    undo_token: Mapped[str | None] = mapped_column(String, nullable=True)
    undo_expires_at: Mapped[str | None] = mapped_column(String, nullable=True)
    verification: Mapped[str | None] = mapped_column(String, nullable=True)  # verified|unverified|mismatch
    error_code: Mapped[str | None] = mapped_column(String, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[str] = mapped_column(String, default=utcnow_iso)
    finished_at: Mapped[str | None] = mapped_column(String, nullable=True)
