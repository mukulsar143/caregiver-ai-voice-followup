import json
import logging

from openai import AsyncOpenAI

from app.core.config import settings
from app.utils.enums import ExtractedResponse

logger = logging.getLogger(__name__)


class OpenAIAnalysisClient:
    def __init__(self) -> None:
        self.enabled = bool(settings.openai_api_key)
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if self.enabled else None

    async def extract_response(self, transcript: str) -> tuple[ExtractedResponse, str]:
        if not self.enabled or not transcript.strip():
            return self._fallback_extract(transcript)

        prompt = (
            "Read the caregiver call transcript and return compact JSON with keys "
            "classification and summary. Allowed classification values: completed, pending, "
            "already_submitted, will_complete_later, unknown."
        )
        try:
            response = await self.client.responses.create(
                model=settings.openai_model,
                input=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": transcript},
                ],
                timeout=15.0,
            )
            text_output = response.output_text
        except Exception as exc:
            logger.warning("openai_request_failed", extra={"error_type": type(exc).__name__})
            return self._fallback_extract(transcript)

        try:
            parsed = json.loads(text_output)
            classification = ExtractedResponse(parsed.get("classification", "unknown"))
            summary = parsed.get("summary", "")
            return classification, summary
        except Exception:
            logger.warning("openai_parse_failed", extra={"output_text": text_output})
            fallback_classification, _ = self._fallback_extract(transcript)
            return fallback_classification, text_output[:500]

    @staticmethod
    def _fallback_extract(transcript: str) -> tuple[ExtractedResponse, str]:
        normalized = transcript.lower().strip()
        if not normalized:
            return ExtractedResponse.unknown, "Transcript was empty."
        if "already submitted" in normalized or "already sent" in normalized:
            return ExtractedResponse.already_submitted, "Caller said the form was already submitted."
        if "completed" in normalized or "done" in normalized or "filled" in normalized:
            return ExtractedResponse.completed, "Caller indicated the form is completed."
        if "later" in normalized or "tomorrow" in normalized or "next week" in normalized:
            return (
                ExtractedResponse.will_complete_later,
                "Caller plans to complete the form later.",
            )
        if "not yet" in normalized or "haven't" in normalized or "need help" in normalized:
            return ExtractedResponse.pending, "Caller has not completed the form yet."
        return ExtractedResponse.unknown, "Could not confidently classify the transcript."
