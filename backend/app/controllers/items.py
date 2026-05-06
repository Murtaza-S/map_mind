from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import Item


async def get_items(
    db: AsyncSession,
    category: str | None = None,
    city: str | None = None,
    offset: int = 0,
    limit: int = 50,
) -> tuple[list[Item], int]:
    """
    Returns (items, total_count) applying optional filters.
    """
    query = select(Item)
    count_query = select(func.count()).select_from(Item)

    if category:
        query = query.where(Item.category == category.lower())
        count_query = count_query.where(Item.category == category.lower())

    if city:
        query = query.where(Item.location_city.ilike(f"%{city}%"))
        count_query = count_query.where(Item.location_city.ilike(f"%{city}%"))

    query = query.order_by(Item.created_at.desc()).offset(offset).limit(limit)

    items_result = await db.execute(query)
    count_result = await db.execute(count_query)

    return items_result.scalars().all(), count_result.scalar()
