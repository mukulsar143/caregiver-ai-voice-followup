from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, TimestampResponse
from app.utils.enums import CaregiverStatus


class CaregiverCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone_number: str = Field(min_length=7, max_length=20)
    status: CaregiverStatus = CaregiverStatus.active


class CaregiverUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone_number: str | None = Field(default=None, min_length=7, max_length=20)
    status: CaregiverStatus | None = None


class CaregiverResponse(TimestampResponse):
    caregiver_id: int
    first_name: str
    last_name: str
    phone_number: str
    status: CaregiverStatus
    last_call_date: datetime | None


class CaregiverListResponse(ORMModel):
    items: list[CaregiverResponse]
    total: int
    next_after_id: int | None = None
