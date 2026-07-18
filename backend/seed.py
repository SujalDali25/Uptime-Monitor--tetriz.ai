import logging
import os
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal
from models import URL

logger = logging.getLogger(__name__)

SEED_URLS = [
    "https://example.com",
    "https://thisdoesnotexist12345.invalid",
]


async def seed_urls() -> None:
    """Insert seed URLs if they don't already exist."""
    async with AsyncSessionLocal() as db:
        for url_str in SEED_URLS:
            result = await db.execute(select(URL).where(URL.url == url_str))
            existing = result.scalar_one_or_none()
            if not existing:
                db.add(URL(url=url_str))
                logger.info(f"Seeded URL: {url_str}")
            else:
                logger.info(f"Seed URL already exists, skipping: {url_str}")
        await db.commit()
