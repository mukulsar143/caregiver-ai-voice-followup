from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from http import HTTPStatus

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppException
from app.integrations.openai_client import OpenAIAnalysisClient
from app.integrations.vapi_client import VapiClient
from app.models.call_log import CallLog
from app.models.retry_queue import RetryQueue
from app.repositories.call_log import CallLogRepository
from app.repositories.caregiver import CaregiverRepository
from app.repositories.retry_queue import RetryQueueRepository
from app.schemas.call import CallTriggerRequest, MockCallLogCreateRequest
from app.utils.enums import CallStatus, RetryStatus

logger = logging.getLogger(__name__)


class CallService:
    def __init__(self, session: Session):
        self.session = session
        self.call_log_repository = CallLogRepository(session)
        self.caregiver_repository = CaregiverRepository(session)
        self.retry_repository = RetryQueueRepository(session)
        self.vapi_client = VapiClient()
        self.openai_client = OpenAIAnalysisClient()

    async def trigger_calls(self, payload: CallTriggerRequest) -> list[int]:
        caregivers = self.caregiver_repository.list_active_for_calling(
            limit=payload.limit,
            caregiver_ids=payload.caregiver_ids,
        )
        if not caregivers:
            raise AppException("No eligible caregivers found for calling", HTTPStatus.NOT_FOUND)

        queued_ids: list[int] = []
        for caregiver in caregivers:
            call_log = CallLog(
                caregiver_id=caregiver.caregiver_id,
                call_status=CallStatus.initiated,
                call_start_time=datetime.now(UTC),
            )
            self.call_log_repository.create(call_log)
            self.session.flush()

            try:
                response = await self.vapi_client.create_outbound_call(
                    phone_number=caregiver.phone_number,
                    metadata={
                        "caregiverId": caregiver.caregiver_id,
                        "callLogId": call_log.call_id,
                    },
                )
                call_log.vapi_call_id = response.get("id")
                caregiver.last_call_date = datetime.now(UTC)
                queued_ids.append(call_log.call_id)
            except AppException:
                call_log.call_status = CallStatus.failed
                self._queue_retry(call_log.call_id, caregiver.caregiver_id, "vapi initiation failed")

        self.session.commit()
        return queued_ids

    async def process_webhook(self, payload_type: str, message: dict) -> None:
        vapi_call_id = message.get("call_id")
        if not vapi_call_id:
            raise AppException("Webhook payload missing call_id", HTTPStatus.BAD_REQUEST)

        call_log = self.call_log_repository.get_by_vapi_call_id(vapi_call_id)
        if call_log is None:
            raise AppException("Call log not found for webhook payload", HTTPStatus.NOT_FOUND)

        call_log.call_status = self._map_status(message.get("status"))
        call_log.transcript = message.get("transcript") or call_log.transcript
        call_log.recording_url = message.get("recording_url") or call_log.recording_url
        call_log.call_start_time = message.get("started_at") or call_log.call_start_time
        call_log.call_end_time = message.get("ended_at") or call_log.call_end_time
        call_log.duration = message.get("duration_seconds") or call_log.duration

        should_analyze = payload_type in {"call.ended", "call.completed"} and bool(call_log.transcript)
        if should_analyze:
            extracted_response, summary = await self.openai_client.extract_response(
                call_log.transcript
            )
            call_log.extracted_response = extracted_response
            call_log.summary = summary

        if call_log.call_status in {CallStatus.failed, CallStatus.missed, CallStatus.voicemail}:
            self._queue_retry(call_log.call_id, call_log.caregiver_id, call_log.call_status.value)

        self.session.commit()

    def manual_retry(self, call_log_id: int) -> None:
        call_log = self.call_log_repository.get(call_log_id)
        if call_log is None:
            raise AppException("Call log not found", HTTPStatus.NOT_FOUND)
        self._queue_retry(call_log.call_id, call_log.caregiver_id, "manual retry")
        self.session.commit()

    def create_mock_call_log(self, payload: MockCallLogCreateRequest) -> CallLog:
        caregiver = self.caregiver_repository.get(payload.caregiver_id)
        if caregiver is None:
            raise AppException("Caregiver not found", HTTPStatus.NOT_FOUND)

        call_log = CallLog(
            caregiver_id=payload.caregiver_id,
            call_status=CallStatus.initiated,
            call_start_time=datetime.now(UTC),
            vapi_call_id=payload.vapi_call_id,
        )
        self.call_log_repository.create(call_log)
        self.session.commit()
        self.session.refresh(call_log)
        return call_log

    async def retry_due_calls(self) -> int:
        retry_items = self.retry_repository.list_due(datetime.now(UTC))
        processed = 0
        for retry_item in retry_items:
            retry_item.status = RetryStatus.processing
            call_log = self.call_log_repository.get(retry_item.call_log_id)
            if call_log is None:
                retry_item.status = RetryStatus.dead_letter
                retry_item.failure_reason = "call log missing"
                continue

            caregiver = self.caregiver_repository.get(retry_item.caregiver_id)
            if caregiver is None:
                retry_item.status = RetryStatus.dead_letter
                retry_item.failure_reason = "caregiver missing"
                continue

            if retry_item.attempts >= settings.call_retry_limit:
                retry_item.status = RetryStatus.dead_letter
                retry_item.failure_reason = "retry limit reached"
                continue

            retry_item.attempts += 1
            call_log.retry_count += 1
            try:
                response = await self.vapi_client.create_outbound_call(
                    caregiver.phone_number,
                    {"caregiverId": caregiver.caregiver_id, "callLogId": call_log.call_id},
                )
                call_log.vapi_call_id = response.get("id")
                call_log.call_status = CallStatus.initiated
                retry_item.status = RetryStatus.completed
                processed += 1
            except AppException as exc:
                retry_item.status = (
                    RetryStatus.dead_letter
                    if retry_item.attempts >= settings.call_retry_limit
                    else RetryStatus.pending
                )
                retry_item.failure_reason = exc.message
                retry_item.scheduled_at = datetime.now(UTC) + timedelta(
                    minutes=settings.call_retry_delay_minutes
                )

        self.session.commit()
        return processed

    def _queue_retry(self, call_log_id: int, caregiver_id: int, reason: str) -> RetryQueue:
        retry_item = RetryQueue(
            call_log_id=call_log_id,
            caregiver_id=caregiver_id,
            scheduled_at=datetime.now(UTC) + timedelta(minutes=settings.call_retry_delay_minutes),
            status=RetryStatus.pending,
            failure_reason=reason,
        )
        return self.retry_repository.create(retry_item)

    @staticmethod
    def _map_status(status: str | None) -> CallStatus:
        mapping = {
            "in-progress": CallStatus.initiated,
            "answered": CallStatus.answered,
            "completed": CallStatus.completed,
            "missed": CallStatus.missed,
            "failed": CallStatus.failed,
            "voicemail": CallStatus.voicemail,
        }
        return mapping.get((status or "").lower(), CallStatus.completed)
