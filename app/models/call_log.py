from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.timestamps import TimestampMixin
from app.utils.enums import CallStatus, ExtractedResponse


class CallLog(TimestampMixin, Base):
    __tablename__ = "call_logs"
    __table_args__ = (
        Index("ix_call_logs_caregiver_created_at", "caregiver_id", "created_at"),
        Index("ix_call_logs_status_created_at", "call_status", "created_at"),
        Index("ix_call_logs_vapi_call_id", "vapi_call_id", unique=True),
    )

    call_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    caregiver_id: Mapped[int] = mapped_column(ForeignKey("caregivers.caregiver_id"), nullable=False)
    call_start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    call_end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration: Mapped[int | None] = mapped_column(Integer, nullable=True)
    call_status: Mapped[CallStatus] = mapped_column(
        Enum(CallStatus), default=CallStatus.queued, nullable=False
    )
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_response: Mapped[ExtractedResponse | None] = mapped_column(
        Enum(ExtractedResponse), nullable=True
    )
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    recording_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    vapi_call_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    caregiver = relationship("Caregiver", back_populates="call_logs", lazy="selectin")
