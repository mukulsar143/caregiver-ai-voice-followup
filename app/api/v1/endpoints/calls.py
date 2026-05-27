from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.schemas.call import (
    CallBatchResponse,
    CallTriggerRequest,
    ManualRetryRequest,
    MockCallLogCreateRequest,
    MockCallLogResponse,
)
from app.services.call_service import CallService

router = APIRouter()


@router.post("/trigger", response_model=CallBatchResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_calls(
    payload: CallTriggerRequest,
    session: Session = Depends(get_db_session),
) -> CallBatchResponse:
    service = CallService(session)
    queued_call_ids = await service.trigger_calls(payload)
    return CallBatchResponse(
        queued_call_ids=queued_call_ids,
        message="Outbound calls initiated",
    )


@router.post("/retry", status_code=status.HTTP_202_ACCEPTED)
async def manual_retry(
    payload: ManualRetryRequest,
    session: Session = Depends(get_db_session),
) -> dict[str, str]:
    service = CallService(session)
    await service.manual_retry(payload.call_log_id)
    return {"message": "Retry scheduled"}


@router.post(
    "/mock-log",
    response_model=MockCallLogResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_mock_call_log(
    payload: MockCallLogCreateRequest,
    session: Session = Depends(get_db_session),
) -> MockCallLogResponse:
    service = CallService(session)
    call_log = await service.create_mock_call_log(payload)
    return MockCallLogResponse(
        call_id=call_log.call_id,
        caregiver_id=call_log.caregiver_id,
        vapi_call_id=call_log.vapi_call_id or "",
        call_status=call_log.call_status,
    )
