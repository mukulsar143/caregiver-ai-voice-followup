from fastapi import APIRouter

from app.api.v1.endpoints import calls, caregivers, dashboard, health, scheduler, webhooks

router = APIRouter()
router.include_router(health.router, tags=["health"])
router.include_router(caregivers.router, prefix="/caregivers", tags=["caregivers"])
router.include_router(calls.router, prefix="/calls", tags=["calls"])
router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
router.include_router(scheduler.router, prefix="/scheduler", tags=["scheduler"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
