from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.retry_queue import RetryQueue
from app.utils.enums import RetryStatus


class RetryQueueRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, retry_item: RetryQueue) -> RetryQueue:
        self.session.add(retry_item)
        self.session.flush()
        return retry_item

    def list_due(self, now: datetime) -> list[RetryQueue]:
        result = self.session.execute(
            select(RetryQueue)
            .where(RetryQueue.status == RetryStatus.pending)
            .where(RetryQueue.scheduled_at <= now)
            .order_by(RetryQueue.scheduled_at.asc())
        )
        return list(result.scalars().all())

    def metrics(self) -> dict[str, int]:
        pending = self.session.scalar(
            select(func.count()).select_from(RetryQueue).where(RetryQueue.status == RetryStatus.pending)
        )
        completed = self.session.scalar(
            select(func.count()).select_from(RetryQueue).where(
                RetryQueue.status == RetryStatus.completed
            )
        )
        dead_letter = self.session.scalar(
            select(func.count()).select_from(RetryQueue).where(
                RetryQueue.status == RetryStatus.dead_letter
            )
        )
        return {
            "pending_retries": int(pending or 0),
            "completed_retries": int(completed or 0),
            "dead_letter_retries": int(dead_letter or 0),
        }
