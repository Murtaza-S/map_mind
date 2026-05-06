import json
from openai import OpenAI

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


class OpenAIProvider(AIProvider):
    def __init__(self):
        self._client = OpenAI(api_key=settings.openai_api_key)

    def analyze(self, caption: str, metadata: dict) -> AnalysisResult:
        user_content = (
            f"Title: {metadata.get('title', '')}\n"
            f"Uploader: {metadata.get('uploader', '')}\n"
            f"Hashtags: {', '.join(metadata.get('hashtags', []))}\n"
            f"Caption:\n{caption}"
        )

        response = self._client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            max_tokens=512,
        )

        data = json.loads(response.choices[0].message.content)
        return AnalysisResult(
            name=data.get("name", ""),
            category=data.get("category", "place"),
            location_city=data.get("location_city", ""),
            location_country=data.get("location_country", ""),
            description=data.get("description", ""),
            tags=data.get("tags", []),
        )
