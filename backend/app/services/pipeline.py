from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import Item
from app.services import downloader
from app.services.ai import get_ai_provider
from app.services import maps
from app.config import settings


async def run(item: Item, db: AsyncSession) -> None:
    try:
        item.status = "processing"
        await db.commit()

        # Step 1: download caption + thumbnail
        result = downloader.download(item.url)

        item.raw_caption = result.caption
        item.thumbnail_path = result.thumbnail_path

        # Step 2: AI analysis from caption
        provider = get_ai_provider()
        analysis = provider.analyze(
            caption=result.caption,
            metadata={
                "title": result.title,
                "uploader": result.uploader,
                "hashtags": result.hashtags,
            },
        )

        item.name = analysis.name
        item.category = analysis.category
        item.location_city = analysis.location_city
        item.location_country = analysis.location_country
        item.description = analysis.description
        item.tags = analysis.tags
        item.ai_provider = settings.ai_provider

        # Step 3: Google Maps enrichment
        place_query = " ".join(filter(None, [analysis.name, analysis.location_city, analysis.location_country]))
        maps_result = maps.search_place(place_query)
        if maps_result:
            item.maps_url = maps_result.maps_url
            item.maps_place_id = maps_result.maps_place_id
            item.maps_rating = maps_result.maps_rating
            item.latitude = maps_result.latitude
            item.longitude = maps_result.longitude

        item.status = "done"
        await db.commit()

    except Exception as exc:
        item.status = "failed"
        item.error_message = str(exc)
        await db.commit()
        raise
