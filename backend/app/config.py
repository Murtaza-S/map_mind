from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal

# Always resolve .env relative to this file's location (backend/app/../.env)
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(_ENV_FILE), env_file_encoding="utf-8")

    # AI
    ai_provider: Literal["claude", "openai", "gemini"] = "claude"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    google_ai_api_key: str = ""

    # Maps
    google_maps_api_key: str = ""

    # Database
    database_url: str = "postgresql+asyncpg://mapmind:mapmind@localhost:5432/mapmind"

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"

    # Storage
    media_dir: str = "./media"


settings = Settings()
