from datetime import datetime

from sqlalchemy import Boolean, DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.timestamps import TimestampMixin


class SchedulerJob(TimestampMixin, Base):
    __tablename__ = "scheduler_jobs"
    __table_args__ = (
        Index("ix_scheduler_jobs_job_name", "job_name", unique=True),
        Index("ix_scheduler_jobs_enabled_next_run_at", "enabled", "next_run_at"),
    )

    scheduler_job_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    job_name: Mapped[str] = mapped_column(String(120), nullable=False)
    cron_expression: Mapped[str | None] = mapped_column(String(50), nullable=True)
    interval_seconds: Mapped[int | None] = mapped_column(nullable=True)
    next_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)
