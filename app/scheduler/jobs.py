import asyncio
import logging
import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.db.session import SessionLocal
from app.services.call_service import CallService

logger = logging.getLogger(__name__)


@dataclass
class RuntimeJob:
    id: str
    interval_seconds: int
    next_run_time: datetime


class SchedulerManager:
    def __init__(self) -> None:
        self.started = False
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._next_run_at: datetime | None = None

    def start(self) -> None:
        if self.started:
            return
        self.started = True
        self._stop_event.clear()
        self._next_run_at = datetime.now(UTC) + timedelta(seconds=settings.scheduler_poll_seconds)
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("scheduler_started")

    def shutdown(self) -> None:
        if self.started:
            self._stop_event.set()
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=1)
            self.started = False
            logger.info("scheduler_stopped")

    def get_jobs(self) -> list[RuntimeJob]:
        if not self.started or self._next_run_at is None:
            return []
        return [
            RuntimeJob(
                id="retry_due_calls",
                interval_seconds=settings.scheduler_poll_seconds,
                next_run_time=self._next_run_at,
            )
        ]

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            asyncio.run(self._retry_due_calls())
            self._next_run_at = datetime.now(UTC) + timedelta(seconds=settings.scheduler_poll_seconds)
            time.sleep(settings.scheduler_poll_seconds)

    async def _retry_due_calls(self) -> None:
        with SessionLocal() as session:
            service = CallService(session)
            processed = await service.retry_due_calls()
            logger.info("retry_worker_completed", extra={"processed": processed})


scheduler_manager = SchedulerManager()
