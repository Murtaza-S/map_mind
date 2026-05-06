import json
import anthropic

from app.config import settings
from app.services.ai.base import AIProvider, AnalysisResult

_SYSTEM_PROMPT = """You are an assistant that extracts structured information from social media captions.
Return ONLY valid JSON with these exact keys:
{
  "name": "<place or dish name>",
  "category": "<food or place>",
  "location_city": "<city name or empty string>",
  "location_country": "<country name or empty string>",
  "description": "<1-2 sentence description>",
  "tags": ["<tag1>", "<tag2>", ...]
}
If information is not available, use empty strings or empty arrays. No extra text."""


class ClaudeProvider(AIProvider):
    def __init__(self):
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    def analyze(self, caption: str, metadata: dict) -> AnalysisResult:
        user_content = (
            f"Title: {metadata.get('title', '')}\n"
            f"Uploader: {metadata.get('uploader', '')}\n"
            f"Hashtags: {', '.join(metadata.get('hashtags', []))}\n"
            f"Caption:\n{caption}"
        )

        message = self._client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=512,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )

        data = json.loads(message.content[0].text)
        return AnalysisResult(
            name=data.get("name", ""),
            category=data.get("category", "place"),
            location_city=data.get("location_city", ""),
            location_country=data.get("location_country", ""),
            description=data.get("description", ""),
            tags=data.get("tags", []),
        )
