from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db_session
from app.schemas.webhook import VapiWebhookPayload
from app.services.call_service import CallService

router = APIRouter()


@router.post("/vapi", status_code=status.HTTP_202_ACCEPTED)
async def vapi_webhook(
    payload: VapiWebhookPayload,
    x_vapi_secret: str | None = Header(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, str]:
    if settings.vapi_webhook_secret and x_vapi_secret != settings.vapi_webhook_secret:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook secret")

    service = CallService(session)
    await service.process_webhook(payload.type, payload.message.model_dump())
    return {"message": "Webhook processed"}
