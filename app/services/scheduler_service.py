from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from app.repositories.scheduler_job import SchedulerJobRepository
from app.scheduler.jobs import scheduler_manager


@dataclass
class RuntimeSchedulerJob:
    """Lightweight representation of a runtime-only scheduler job."""

    scheduler_job_id: int
    job_name: str
    cron_expression: str | None
    interval_seconds: int | None
    next_run_at: datetime | None
    enabled: bool


class SchedulerService:
    def __init__(self, session: Session):
        self.repository = SchedulerJobRepository(session)

    def list_jobs(self) -> list:
        persisted_jobs = self.repository.list()
        if persisted_jobs:
            return persisted_jobs

        runtime_jobs = scheduler_manager.get_jobs()
        return [
            RuntimeSchedulerJob(
                scheduler_job_id=0,
                job_name=job.id,
                cron_expression=None,
                interval_seconds=job.interval_seconds,
                next_run_at=job.next_run_time,
                enabled=True,
            )
            for job in runtime_jobs
        ]
