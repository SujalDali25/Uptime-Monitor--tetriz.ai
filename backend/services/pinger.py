import logging
import time
from datetime import datetime, timezone

import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from database import AsyncSessionLocal
from models import URL, PingResult

logger = logging.getLogger(__name__)

PING_INTERVAL_SECONDS = 60
PING_TIMEOUT_SECONDS = 10

_scheduler = AsyncIOScheduler()


async def ping_url(url_id: int, url_str: str) -> None:
    """Ping a single URL, record result in DB. All errors are handled gracefully."""
    start_ms = time.monotonic()
    status_code: int = 0
    response_time_ms: int = PING_TIMEOUT_SECONDS * 1000
    is_up: bool = False

    try:
        async with httpx.AsyncClient(timeout=PING_TIMEOUT_SECONDS) as client:
            response = await client.get(url_str, follow_redirects=True)
        elapsed_ms = int((time.monotonic() - start_ms) * 1000)
        status_code = response.status_code
        response_time_ms = elapsed_ms
        is_up = status_code < 400
        logger.info(f"PING {url_str} → {status_code} in {elapsed_ms}ms (up={is_up})")

    except httpx.ConnectTimeout:
        logger.warning(f"PING {url_str} → ConnectTimeout (DOWN)")
    except httpx.ReadTimeout:
        logger.warning(f"PING {url_str} → ReadTimeout (DOWN)")
    except httpx.ConnectError:
        logger.warning(f"PING {url_str} → ConnectError (DOWN)")
    except httpx.TimeoutException:
        logger.warning(f"PING {url_str} → TimeoutException (DOWN)")
    except Exception as exc:
        logger.error(f"PING {url_str} → Unexpected error: {exc!r} (DOWN, skipping)")

    # Always write a result row, even on failure
    try:
        async with AsyncSessionLocal() as db:
            result = PingResult(
                url_id=url_id,
                status_code=status_code,
                response_time_ms=response_time_ms,
                timestamp=datetime.now(timezone.utc),
                is_up=is_up,
            )
            db.add(result)
            await db.commit()
    except Exception as db_exc:
        logger.error(f"Failed to save ping result for {url_str}: {db_exc!r}")


async def ping_all_urls() -> None:
    """Query all registered URLs and ping each one. Called by APScheduler every 60s."""
    logger.info("Scheduler: starting ping cycle...")
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(URL))
            urls = result.scalars().all()
        if not urls:
            logger.info("Scheduler: no URLs registered, skipping cycle.")
            return
        for url_obj in urls:
            await ping_url(url_obj.id, url_obj.url)
        logger.info(f"Scheduler: ping cycle complete — {len(urls)} URL(s) checked.")
    except Exception as exc:
        logger.error(f"Scheduler: ping cycle failed: {exc!r}")


def start_scheduler() -> None:
    """Start the APScheduler background scheduler. Called from FastAPI lifespan."""
    _scheduler.add_job(
        ping_all_urls,
        trigger="interval",
        seconds=PING_INTERVAL_SECONDS,
        id="ping_all",
        replace_existing=True,
        next_run_time=datetime.now(timezone.utc),  # run immediately on startup
    )
    _scheduler.start()
    logger.info(f"Scheduler started — pinging every {PING_INTERVAL_SECONDS}s.")


def stop_scheduler() -> None:
    """Gracefully shut down the scheduler. Called from FastAPI lifespan shutdown."""
    if _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped.")
