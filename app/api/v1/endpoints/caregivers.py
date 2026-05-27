from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.schemas.caregiver import (
    CaregiverCreate,
    CaregiverListResponse,
    CaregiverResponse,
    CaregiverUpdate,
)
from app.services.caregiver_service import CaregiverService

router = APIRouter()


@router.post("", response_model=CaregiverResponse, status_code=status.HTTP_201_CREATED)
async def create_caregiver(
    payload: CaregiverCreate,
    session: Session = Depends(get_db_session),
) -> CaregiverResponse:
    service = CaregiverService(session)
    return CaregiverResponse.model_validate(await service.create_caregiver(payload))


@router.get("", response_model=CaregiverListResponse)
async def list_caregivers(
    limit: int = 100,
    offset: int = 0,
    after_id: int | None = None,
    session: Session = Depends(get_db_session),
) -> CaregiverListResponse:
    service = CaregiverService(session)
    items, total = await service.list_caregivers(limit=limit, offset=offset, after_id=after_id)
    return CaregiverListResponse(
        items=[CaregiverResponse.model_validate(item) for item in items],
        total=total,
        next_after_id=items[-1].caregiver_id if items else None,
    )


@router.get("/{caregiver_id}", response_model=CaregiverResponse)
async def get_caregiver(
    caregiver_id: int,
    session: Session = Depends(get_db_session),
) -> CaregiverResponse:
    service = CaregiverService(session)
    return CaregiverResponse.model_validate(await service.get_caregiver(caregiver_id))


@router.put("/{caregiver_id}", response_model=CaregiverResponse)
async def update_caregiver(
    caregiver_id: int,
    payload: CaregiverUpdate,
    session: Session = Depends(get_db_session),
) -> CaregiverResponse:
    service = CaregiverService(session)
    return CaregiverResponse.model_validate(await service.update_caregiver(caregiver_id, payload))


@router.delete("/{caregiver_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_caregiver(
    caregiver_id: int,
    session: Session = Depends(get_db_session),
) -> Response:
    service = CaregiverService(session)
    await service.delete_caregiver(caregiver_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
