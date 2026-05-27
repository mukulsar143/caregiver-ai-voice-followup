from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.caregiver import Caregiver
from app.utils.enums import CaregiverStatus


class CaregiverRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, caregiver: Caregiver) -> Caregiver:
        self.session.add(caregiver)
        self.session.flush()
        return caregiver

    def get(self, caregiver_id: int) -> Caregiver | None:
        result = self.session.execute(
            select(Caregiver).where(Caregiver.caregiver_id == caregiver_id)
        )
        return result.scalar_one_or_none()

    def list(
        self, limit: int = 100, offset: int = 0, after_id: int | None = None
    ) -> tuple[list[Caregiver], int]:
        query = select(Caregiver).order_by(Caregiver.caregiver_id.asc()).limit(limit)
        if after_id is not None:
            query = query.where(Caregiver.caregiver_id > after_id)
        else:
            query = query.offset(offset)
        items = self.session.execute(query)
        total = self.session.execute(select(func.count()).select_from(Caregiver))
        return list(items.scalars().all()), int(total.scalar_one())

    def list_active_for_calling(
        self, limit: int, caregiver_ids: list[int] | None = None
    ) -> list[Caregiver]:
        query = select(Caregiver).where(Caregiver.status == CaregiverStatus.active).limit(limit)
        if caregiver_ids:
            query = query.where(Caregiver.caregiver_id.in_(caregiver_ids))
        result = self.session.execute(query)
        return list(result.scalars().all())

    def delete(self, caregiver: Caregiver) -> None:
        self.session.delete(caregiver)
