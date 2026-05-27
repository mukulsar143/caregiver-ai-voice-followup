from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.timestamps import TimestampMixin
from app.utils.enums import RetryStatus


class RetryQueue(TimestampMixin, Base):
    __tablename__ = "retry_queue"
    __table_args__ = (
        Index("ix_retry_queue_status_scheduled_at", "status", "scheduled_at"),
        Index("ix_retry_queue_call_log_id", "call_log_id"),
    )

    retry_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    call_log_id: Mapped[int] = mapped_column(ForeignKey("call_logs.call_id"), nullable=False)
    caregiver_id: Mapped[int] = mapped_column(ForeignKey("caregivers.caregiver_id"), nullable=False)
    status: Mapped[RetryStatus] = mapped_column(
        Enum(RetryStatus), default=RetryStatus.pending, nullable=False
    )
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failure_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
