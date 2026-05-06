import httpx
from dataclasses import dataclass

from app.config import settings


@dataclass
class MapsResult:
    maps_url: str
    maps_place_id: str
    maps_rating: float | None
    latitude: float | None
    longitude: float | None


def search_place(query: str) -> MapsResult | None:
    if not settings.google_maps_api_key or not query.strip():
        return None

    params = {
        "input": query,
        "inputtype": "textquery",
        "fields": "place_id,name,rating,geometry",
        "key": settings.google_maps_api_key,
    }

    with httpx.Client(timeout=10) as client:
        resp = client.get(
            "https://maps.googleapis.com/maps/api/place/findplacefromtext/json",
            params=params,
        )
        resp.raise_for_status()
        data = resp.json()

    candidates = data.get("candidates", [])
    if not candidates:
        return None

    place = candidates[0]
    place_id = place.get("place_id", "")
    rating = place.get("rating")
    location = place.get("geometry", {}).get("location", {})

    maps_url = f"https://www.google.com/maps/place/?q=place_id:{place_id}" if place_id else ""

    return MapsResult(
        maps_url=maps_url,
        maps_place_id=place_id,
        maps_rating=rating,
        latitude=location.get("lat"),
        longitude=location.get("lng"),
    )
