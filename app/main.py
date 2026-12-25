"""FastAPI application factory and entrypoint."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from starlette.middleware.sessions import SessionMiddleware

from app.api.routes import analyze, health, rules
from app.config import get_settings
from app.logging import get_logger, setup_logging
from app.telemetry import init_telemetry

logger = get_logger(__name__)
INDEX_PATH = Path(__file__).with_name("templates") / "index.html"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    if settings.is_production and settings.secret_key.get_secret_value() == "dev-only-change-me":
        raise RuntimeError("SECRET_KEY must be changed in production")
    setup_logging(settings.log_level)
    init_telemetry(settings)
    for directory in (settings.data_dir, settings.cache_dir):
        directory.mkdir(parents=True, exist_ok=True)
    logger.info("app.start", app=settings.app_name, version=settings.app_version, env=settings.env)
    yield
    logger.info("app.stop", app=settings.app_name)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Government bid-readiness and tender-compliance copilot for Philippine MSMEs.",
        lifespan=lifespan,
    )
    application.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key.get_secret_value(),
        session_cookie="bidabida_session",
        max_age=settings.session_ttl_minutes * 60,
        same_site="lax",
        https_only=settings.is_production,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    application.include_router(health.router)
    application.include_router(analyze.router, prefix="/api")
    application.include_router(rules.router, prefix="/api")

    @application.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index() -> HTMLResponse:
        return HTMLResponse(INDEX_PATH.read_text(encoding="utf-8"))

    return application


app = create_app()
