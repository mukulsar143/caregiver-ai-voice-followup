from datetime import date

from pydantic import BaseModel


class DashboardMetricsResponse(BaseModel):
    total_calls: int
    answered_calls: int
    failed_calls: int
    completed_forms: int
    pending_forms: int
    voicemail_calls: int


class DailyAnalyticsItem(BaseModel):
    metric_date: date
    total_calls: int
    answered_calls: int
    failed_calls: int
    completed_forms: int
    pending_forms: int
    retry_attempts: int


class RetryMetricsResponse(BaseModel):
    pending_retries: int
    completed_retries: int
    dead_letter_retries: int
