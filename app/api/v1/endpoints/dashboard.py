from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.schemas.dashboard import (
    DailyAnalyticsItem,
    DashboardMetricsResponse,
    RetryMetricsResponse,
)
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/metrics", response_model=DashboardMetricsResponse)
async def dashboard_metrics(
    session: Session = Depends(get_db_session),
) -> DashboardMetricsResponse:
    service = DashboardService(session)
    return DashboardMetricsResponse(**await service.get_metrics())


@router.get("/daily-analytics", response_model=list[DailyAnalyticsItem])
async def daily_analytics(
    session: Session = Depends(get_db_session),
) -> list[DailyAnalyticsItem]:
    service = DashboardService(session)
    return [DailyAnalyticsItem(**item) for item in await service.get_daily_analytics()]


@router.get("/retry-metrics", response_model=RetryMetricsResponse)
async def retry_metrics(
    session: Session = Depends(get_db_session),
) -> RetryMetricsResponse:
    service = DashboardService(session)
    return RetryMetricsResponse(**await service.get_retry_metrics())
