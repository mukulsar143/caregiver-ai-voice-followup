from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.schemas.scheduler import SchedulerJobResponse, SchedulerTriggerResponse
from app.services.call_service import CallService
from app.services.scheduler_service import SchedulerService

router = APIRouter()


@router.get("/jobs", response_model=list[SchedulerJobResponse])
async def list_scheduler_jobs(
    session: Session = Depends(get_db_session),
) -> list[SchedulerJobResponse]:
    service = SchedulerService(session)
    jobs = await service.list_jobs()
    return [SchedulerJobResponse.model_validate(job, from_attributes=True) for job in jobs]


@router.post("/run-retries", response_model=SchedulerTriggerResponse)
async def run_retries(
    session: Session = Depends(get_db_session),
) -> SchedulerTriggerResponse:
    service = CallService(session)
    processed = await service.retry_due_calls()
    return SchedulerTriggerResponse(message=f"Processed {processed} retry calls")
