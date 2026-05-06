import asyncio
import uuid

from celery import Celery
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings

celery_app = Celery("mapmind", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"


@celery_app.task(name="tasks.process_item", bind=True, max_retries=2)
def process_item(self, item_id: str) -> None:
    asyncio.run(_process_async(item_id))


async def _process_async(item_id: str) -> None:
    from app.models.item import Item
    from app.services.pipeline import run
    # Re-read settings fresh inside the worker process to avoid inheriting stale config from main process
    from app.config import Settings
    worker_settings = Settings()

    engine = create_async_engine(worker_settings.database_url, poolclass=NullPool)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as db:
        result = await db.execute(select(Item).where(Item.id == uuid.UUID(item_id)))
        item = result.scalar_one()
        await run(item, db)

    await engine.dispose()
