import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import URL, PingResult
from schemas import UrlCreate, UrlResponse, UrlWithStatus, PingResultResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/urls", tags=["urls"])


@router.post("", response_model=UrlResponse, status_code=status.HTTP_201_CREATED)
async def create_url(payload: UrlCreate, db: AsyncSession = Depends(get_db)) -> UrlResponse:
    """Register a new URL to monitor. Rejects duplicates with 409."""
    result = await db.execute(select(URL).where(URL.url == payload.url))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="URL already registered")
    url_obj = URL(url=payload.url)
    db.add(url_obj)
    await db.commit()
    await db.refresh(url_obj)
    logger.info(f"Registered URL: {url_obj.url}")
    return UrlResponse.model_validate(url_obj)


@router.get("", response_model=list[UrlWithStatus])
async def list_urls(db: AsyncSession = Depends(get_db)) -> list[UrlWithStatus]:
    """Return all monitored URLs with their latest ping status."""
    result = await db.execute(select(URL))
    urls = result.scalars().all()
    output: list[UrlWithStatus] = []
    for url_obj in urls:
        # Fetch latest ping result for this URL
        pr_result = await db.execute(
            select(PingResult)
            .where(PingResult.url_id == url_obj.id)
            .order_by(PingResult.timestamp.desc())
            .limit(1)
        )
        latest_ping = pr_result.scalar_one_or_none()
        entry = UrlWithStatus(
            id=url_obj.id,
            url=url_obj.url,
            created_at=url_obj.created_at,
            is_up=latest_ping.is_up if latest_ping else None,
            response_time_ms=latest_ping.response_time_ms if latest_ping else None,
            last_checked=latest_ping.timestamp if latest_ping else None,
        )
        output.append(entry)
    return output


@router.get("/{url_id}/history", response_model=list[PingResultResponse])
async def get_url_history(url_id: int, db: AsyncSession = Depends(get_db)) -> list[PingResultResponse]:
    """Return all ping history for a URL, newest first."""
    url_result = await db.execute(select(URL).where(URL.id == url_id))
    url_obj = url_result.scalar_one_or_none()
    if not url_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    pr_result = await db.execute(
        select(PingResult)
        .where(PingResult.url_id == url_id)
        .order_by(PingResult.timestamp.desc())
    )
    pings = pr_result.scalars().all()
    return [PingResultResponse.model_validate(p) for p in pings]


@router.delete("/{url_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_url(url_id: int, db: AsyncSession = Depends(get_db)) -> None:
    """Remove a URL from monitoring. Cascades to ping history."""
    url_result = await db.execute(select(URL).where(URL.id == url_id))
    url_obj = url_result.scalar_one_or_none()
    if not url_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    await db.delete(url_obj)
    await db.commit()
    logger.info(f"Deleted URL id={url_id}")
