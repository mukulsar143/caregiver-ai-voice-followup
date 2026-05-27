from __future__ import annotations

from datetime import date

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.call_log import CallLog
from app.utils.enums import CallStatus, ExtractedResponse


class CallLogRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, call_log: CallLog) -> CallLog:
        self.session.add(call_log)
        self.session.flush()
        return call_log

    def get(self, call_id: int) -> CallLog | None:
        result = self.session.execute(select(CallLog).where(CallLog.call_id == call_id))
        return result.scalar_one_or_none()

    def get_by_vapi_call_id(self, vapi_call_id: str) -> CallLog | None:
        result = self.session.execute(
            select(CallLog).where(CallLog.vapi_call_id == vapi_call_id)
        )
        return result.scalar_one_or_none()

    def metrics(self) -> dict[str, int]:
        """Aggregated dashboard metrics in a single query."""
        row = self.session.execute(
            select(
                func.count(CallLog.call_id).label("total_calls"),
                func.sum(case((CallLog.call_status == CallStatus.answered, 1), else_=0)).label(
                    "answered_calls"
                ),
                func.sum(case((CallLog.call_status == CallStatus.failed, 1), else_=0)).label(
                    "failed_calls"
                ),
                func.sum(
                    case((CallLog.extracted_response == ExtractedResponse.completed, 1), else_=0)
                ).label("completed_forms"),
                func.sum(
                    case(
                        (
                            CallLog.extracted_response.in_(
                                [ExtractedResponse.pending, ExtractedResponse.will_complete_later]
                            ),
                            1,
                        ),
                        else_=0,
                    )
                ).label("pending_forms"),
                func.sum(case((CallLog.call_status == CallStatus.voicemail, 1), else_=0)).label(
                    "voicemail_calls"
                ),
            )
        ).one()
        return {
            "total_calls": int(row.total_calls or 0),
            "answered_calls": int(row.answered_calls or 0),
            "failed_calls": int(row.failed_calls or 0),
            "completed_forms": int(row.completed_forms or 0),
            "pending_forms": int(row.pending_forms or 0),
            "voicemail_calls": int(row.voicemail_calls or 0),
        }

    def daily_analytics(self) -> list[dict]:
        result = self.session.execute(
            select(
                func.date(CallLog.created_at).label("metric_date"),
                func.count(CallLog.call_id).label("total_calls"),
                func.sum(case((CallLog.call_status == CallStatus.answered, 1), else_=0)).label(
                    "answered_calls"
                ),
                func.sum(case((CallLog.call_status == CallStatus.failed, 1), else_=0)).label(
                    "failed_calls"
                ),
                func.sum(
                    case((CallLog.extracted_response == ExtractedResponse.completed, 1), else_=0)
                ).label("completed_forms"),
                func.sum(
                    case(
                        (
                            CallLog.extracted_response.in_(
                                [ExtractedResponse.pending, ExtractedResponse.will_complete_later]
                            ),
                            1,
                        ),
                        else_=0,
                    )
                ).label("pending_forms"),
            )
            .group_by(func.date(CallLog.created_at))
            .order_by(func.date(CallLog.created_at).desc())
        )
        return [
            {
                "metric_date": row.metric_date
                if isinstance(row.metric_date, date)
                else row.metric_date,
                "total_calls": int(row.total_calls or 0),
                "answered_calls": int(row.answered_calls or 0),
                "failed_calls": int(row.failed_calls or 0),
                "completed_forms": int(row.completed_forms or 0),
                "pending_forms": int(row.pending_forms or 0),
            }
            for row in result
        ]
