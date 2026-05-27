from __future__ import annotations

from http import HTTPStatus

from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.caregiver import Caregiver
from app.repositories.caregiver import CaregiverRepository
from app.schemas.caregiver import CaregiverCreate, CaregiverUpdate


class CaregiverService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = CaregiverRepository(session)

    def create_caregiver(self, payload: CaregiverCreate) -> Caregiver:
        caregiver = Caregiver(**payload.model_dump())
        caregiver = self.repository.create(caregiver)
        self.session.commit()
        self.session.refresh(caregiver)
        return caregiver

    def list_caregivers(
        self, limit: int, offset: int, after_id: int | None = None
    ) -> tuple[list[Caregiver], int]:
        return self.repository.list(limit=limit, offset=offset, after_id=after_id)

    def get_caregiver(self, caregiver_id: int) -> Caregiver:
        caregiver = self.repository.get(caregiver_id)
        if caregiver is None:
            raise AppException("Caregiver not found", HTTPStatus.NOT_FOUND)
        return caregiver

    def update_caregiver(self, caregiver_id: int, payload: CaregiverUpdate) -> Caregiver:
        caregiver = self.get_caregiver(caregiver_id)
        for field, value in payload.model_dump(exclude_none=True).items():
            setattr(caregiver, field, value)
        self.session.commit()
        self.session.refresh(caregiver)
        return caregiver

    def delete_caregiver(self, caregiver_id: int) -> None:
        caregiver = self.get_caregiver(caregiver_id)
        self.repository.delete(caregiver)
        self.session.commit()
