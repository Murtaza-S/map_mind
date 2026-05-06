import uuid
from datetime import datetime

from pydantic import BaseModel, HttpUrl


class IngestRequest(BaseModel):
    url: str


class IngestResponse(BaseModel):
    job_id: uuid.UUID
    status: str


class ItemResponse(BaseModel):
    id: uuid.UUID
    url: str
    status: str
    error_message: str | None = None

    name: str | None = None
    category: str | None = None
    location_city: str | None = None
    location_country: str | None = None
    description: str | None = None
    tags: list[str] | None = None

    ai_provider: str | None = None

    maps_url: str | None = None
    maps_place_id: str | None = None
    maps_rating: float | None = None
    latitude: float | None = None
    longitude: float | None = None

    thumbnail_path: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ItemListResponse(BaseModel):
    items: list[ItemResponse]
    total: int
