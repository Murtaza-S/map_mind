from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.ingest import validate_and_normalise, IngestValidationError
from app.db import get_db
from app.models.item import Item
from app.schemas.item import IngestRequest, IngestResponse
from app.tasks.process import process_item

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("", response_model=IngestResponse, status_code=202)
async def ingest(request: IngestRequest, db: AsyncSession = Depends(get_db)):
    try:
        clean_url = validate_and_normalise(request)
    except IngestValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    item = Item(url=clean_url, status="pending")
    db.add(item)
    await db.commit()
    await db.refresh(item)

    process_item.delay(str(item.id))

    return IngestResponse(job_id=item.id, status=item.status)
