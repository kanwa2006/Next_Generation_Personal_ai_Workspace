from __future__ import annotations

from sqlalchemy import ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, new_id, utcnow_iso


class Run(Base):
    __tablename__ = "runs"
    __table_args__ = (
        Index("ix_runs_user_created", "user_id", "created_at"),
        Index("ix_runs_user_status", "user_id", "status"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    goal_text: Mapped[str] = mapped_column(Text, nullable=False)
    stage: Mapped[str] = mapped_column(String, nullable=False, default="interpret")
    status: Mapped[str] = mapped_column(String, nullable=False, default="running")
    structured_goal: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    context_summary: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    brief_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    failure_code: Mapped[str | None] = mapped_column(String, nullable=True)
    failure_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    parent_run_id: Mapped[str | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    created_at: Mapped[str] = mapped_column(String, default=utcnow_iso)
    completed_at: Mapped[str | None] = mapped_column(String, nullable=True)
    # Pending Standing Decision offer from the LEARN stage (ADR-005). At most
    # one per run; cleared once accepted or declined. offer_id == run.id.
    learn_offer: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # The narrative Workspace Brief from PLAN (UX hotfix): executive_summary,
    # key_insights, suggested_priorities, recommendations, open_questions.
    # Read-only presentation content — never grounded/cited like claims are.
    brief_sections: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class RunEvent(Base):
    __tablename__ = "run_events"
    __table_args__ = (
        UniqueConstraint("run_id", "seq", name="uq_run_events_seq"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_id)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[str] = mapped_column(String, default=utcnow_iso)
