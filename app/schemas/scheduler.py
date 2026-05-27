from datetime import datetime

from pydantic import BaseModel


class SchedulerJobResponse(BaseModel):
    scheduler_job_id: int
    job_name: str
    cron_expression: str | None
    interval_seconds: int | None
    next_run_at: datetime | None
    enabled: bool


class SchedulerTriggerResponse(BaseModel):
    message: str
