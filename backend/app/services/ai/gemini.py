import json
from google import genai
from google.genai import types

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


class GeminiProvider(AIProvider):
    def __init__(self):
        self._client = genai.Client(api_key=settings.google_ai_api_key)

    def analyze(self, caption: str, metadata: dict) -> AnalysisResult:
        user_content = (
            f"Title: {metadata.get('title', '')}\n"
            f"Uploader: {metadata.get('uploader', '')}\n"
            f"Hashtags: {', '.join(metadata.get('hashtags', []))}\n"
            f"Caption:\n{caption}"
        )

        response = self._client.models.generate_content(
            model="gemini-2.0-flash",
            contents=user_content,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM_PROMPT,
                max_output_tokens=512,
            ),
        )

        data = json.loads(response.text)
        return AnalysisResult(
            name=data.get("name", ""),
            category=data.get("category", "place"),
            location_city=data.get("location_city", ""),
            location_country=data.get("location_country", ""),
            description=data.get("description", ""),
            tags=data.get("tags", []),
        )
