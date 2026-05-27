from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, TimestampResponse
from app.utils.enums import CallStatus, ExtractedResponse


class CallTriggerRequest(BaseModel):
    caregiver_ids: list[int] | None = None
    limit: int = Field(default=20, ge=1, le=500)


class ManualRetryRequest(BaseModel):
    call_log_id: int


class MockCallLogCreateRequest(BaseModel):
    caregiver_id: int
    vapi_call_id: str = Field(min_length=3, max_length=255)


class CallLogResponse(TimestampResponse):
    call_id: int
    caregiver_id: int
    call_start_time: datetime | None
    call_end_time: datetime | None
    duration: int | None
    call_status: CallStatus
    transcript: str | None
    extracted_response: ExtractedResponse | None
    summary: str | None
    recording_url: str | None
    vapi_call_id: str | None
    retry_count: int


class CallBatchResponse(ORMModel):
    queued_call_ids: list[int]
    message: str


class MockCallLogResponse(ORMModel):
    call_id: int
    caregiver_id: int
    vapi_call_id: str
    call_status: CallStatus
