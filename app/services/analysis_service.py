from app.integrations.openai_client import OpenAIAnalysisClient
from app.utils.enums import ExtractedResponse


class AnalysisService:
    def __init__(self) -> None:
        self.client = OpenAIAnalysisClient()

    async def analyze_transcript(self, transcript: str) -> tuple[ExtractedResponse, str]:
        return await self.client.extract_response(transcript)
