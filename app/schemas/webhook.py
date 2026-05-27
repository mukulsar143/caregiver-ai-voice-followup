from datetime import datetime

from pydantic import BaseModel


class VapiMessage(BaseModel):
    call_id: str | None = None
    status: str | None = None
    transcript: str | None = None
    recording_url: str | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    duration_seconds: int | None = None


class VapiWebhookPayload(BaseModel):
    type: str
    message: VapiMessage
