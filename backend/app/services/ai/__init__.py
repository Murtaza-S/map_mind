from app.config import settings
from app.services.ai.base import AIProvider


def get_ai_provider() -> AIProvider:
    if settings.ai_provider == "claude":
        from app.services.ai.claude import ClaudeProvider
        return ClaudeProvider()
    elif settings.ai_provider == "openai":
        from app.services.ai.openai_provider import OpenAIProvider
        return OpenAIProvider()
    elif settings.ai_provider == "gemini":
        from app.services.ai.gemini import GeminiProvider
        return GeminiProvider()
    raise ValueError(f"Unknown AI provider: {settings.ai_provider}")
