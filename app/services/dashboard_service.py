from __future__ import annotations

from sqlalchemy.orm import Session

from app.repositories.call_log import CallLogRepository
from app.repositories.retry_queue import RetryQueueRepository


class DashboardService:
    def __init__(self, session: Session):
        self.call_log_repository = CallLogRepository(session)
        self.retry_repository = RetryQueueRepository(session)

    def get_metrics(self) -> dict[str, int]:
        return self.call_log_repository.metrics()

    def get_daily_analytics(self) -> list[dict]:
        analytics = self.call_log_repository.daily_analytics()
        retry_metrics = self.retry_repository.metrics()
        for item in analytics:
            item["retry_attempts"] = retry_metrics["completed_retries"] + retry_metrics["pending_retries"]
        return analytics

    def get_retry_metrics(self) -> dict[str, int]:
        return self.retry_repository.metrics()
