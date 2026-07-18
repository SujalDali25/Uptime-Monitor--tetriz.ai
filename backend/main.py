import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from database import engine, Base
from routers.urls import router as urls_router
from seed import seed_urls

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Resolve frontend directory: /app/frontend inside Docker, ./frontend locally (when run from backend/)
FRONTEND_DIR = Path(__file__).parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create DB tables, seed URLs, start scheduler
    os.makedirs("data", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created/verified.")
    await seed_urls()
    logger.info("Seed complete.")

    # Import and start scheduler (Phase 4 will create pinger.py)
    try:
        from services.pinger import start_scheduler
        start_scheduler()
        logger.info("Ping scheduler started.")
    except ImportError:
        logger.warning("pinger.py not found — scheduler not started (Phase 4).")

    yield

    # Shutdown: stop scheduler
    try:
        from services.pinger import stop_scheduler
        stop_scheduler()
    except Exception:
        pass


app = FastAPI(title="Uptime Monitor", lifespan=lifespan)

# API routes
app.include_router(urls_router)

# Serve static frontend files at /static/* so FastAPI doesn't conflict with /
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    """Serve the dashboard index.html at root."""
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/{filename}", include_in_schema=False)
async def serve_static_file(filename: str) -> FileResponse:
    """Serve style.css and app.js directly from root path as the HTML references them."""
    file_path = FRONTEND_DIR / filename
    if file_path.exists() and file_path.suffix in (".css", ".js"):
        return FileResponse(str(file_path))
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Not found")
