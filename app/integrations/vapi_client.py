import logging

import httpx

from app.core.config import settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class VapiClient:
    def __init__(self) -> None:
        self.base_url = settings.vapi_base_url
        self.headers = {
            "Authorization": f"Bearer {settings.vapi_api_key}",
            "Content-Type": "application/json",
        }

    async def create_outbound_call(self, phone_number: str, metadata: dict) -> dict:
        payload = {
            "assistantId": settings.vapi_assistant_id,
            "phoneNumberId": settings.vapi_phone_number_id,
            "customer": {"number": phone_number},
            "metadata": metadata,
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(f"{self.base_url}/call", headers=self.headers, json=payload)
        if response.is_error:
            logger.error("vapi_outbound_call_failed", extra={"response_text": response.text})
            raise AppException("Failed to create Vapi outbound call", response.status_code)
        return response.json()
