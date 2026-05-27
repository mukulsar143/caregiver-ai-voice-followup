from datetime import datetime

from sqlalchemy import DateTime, Enum, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.timestamps import TimestampMixin
from app.utils.enums import CaregiverStatus


class Caregiver(TimestampMixin, Base):
    __tablename__ = "caregivers"
    __table_args__ = (
        Index("ix_caregivers_phone_number", "phone_number", unique=True),
        Index("ix_caregivers_status_last_call_date", "status", "last_call_date"),
    )

    caregiver_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[CaregiverStatus] = mapped_column(
        Enum(CaregiverStatus),
        default=CaregiverStatus.active,
        nullable=False,
    )
    last_call_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    call_logs = relationship("CallLog", back_populates="caregiver", lazy="selectin")
