import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import engine, run_migrations
from app.seed_data import seed_database
from app.api import api_router
from app.services.ai_tutor import ai_mode
from app.services.ai.llm_client import LLMClient

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Apply Alembic migrations, then idempotently seed curriculum content
    run_migrations()
    seed_database()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["DevOps"])
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    except SQLAlchemyError:
        logger.exception("Database health check failed")
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None

    return {
        "status": "healthy",
        "service": "Hát-Hét Dislexia Backend",
        "version": settings.VERSION,
        "database": "connected",
        "db_dialect": engine.dialect.name,
        "ai_mode": ai_mode(),
        "ai_provider": LLMClient.configured_provider() if ai_mode() == "llm" else None
    }

# Serve frontend build if exists
frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        # unknown API routes must stay 404 instead of falling back to index.html
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        file_path = os.path.realpath(os.path.join(frontend_dist, full_path))
        if not file_path.startswith(frontend_dist + os.sep):  # no path traversal outside dist/
            return FileResponse(os.path.join(frontend_dist, "index.html"))
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
