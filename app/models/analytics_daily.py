from datetime import date

from sqlalchemy import Date, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.timestamps import TimestampMixin


class AnalyticsDaily(TimestampMixin, Base):
    __tablename__ = "analytics_daily"
    __table_args__ = (Index("ix_analytics_daily_metric_date", "metric_date", unique=True),)

    analytics_daily_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    metric_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_calls: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    answered_calls: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_calls: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completed_forms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    pending_forms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    retry_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
