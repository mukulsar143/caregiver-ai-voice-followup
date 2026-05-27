from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.scheduler_job import SchedulerJob


class SchedulerJobRepository:
    def __init__(self, session: Session):
        self.session = session

    def list(self) -> list[SchedulerJob]:
        result = self.session.execute(select(SchedulerJob).order_by(SchedulerJob.job_name.asc()))
        return list(result.scalars().all())
