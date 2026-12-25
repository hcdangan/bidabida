"""Health and readiness endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(settings: Annotated[Settings, Depends(get_settings)]) -> dict[str, object]:
    """Return service health and configuration presence."""
    checks = {
        "longcat": "configured" if settings.longcat_api_key else "missing",
        "deepseek": "configured" if settings.deepseek_api_key else "missing",
        "langsmith": "configured" if settings.langsmith_api_key else "missing",
        "data_dir": str(settings.data_dir),
    }
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.env,
        "checks": checks,
    }
