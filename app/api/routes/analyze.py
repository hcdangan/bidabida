"""Analyze endpoint: one bid-readiness run for one document."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from app.agent.factory import get_planner
from app.api.deps import get_config, get_rate_limiter, get_session_id
from app.config import Settings
from app.guardrails.rate_limit import RateLimiter
from app.schemas.document import AnalyzeRequest
from app.schemas.report import Report

router = APIRouter(tags=["analyze"])


@router.post("/analyze")
async def analyze(
    payload: AnalyzeRequest,
    session_id: Annotated[str, Depends(get_session_id)],
    limiter: Annotated[RateLimiter, Depends(get_rate_limiter)],
) -> dict[str, Any]:
    """Run the guarded workflow and return the cited report, or a message to show the user."""
    settings: Settings = get_config()
    limit = limiter.check(session_id)
    if not limit.allowed:
        raise HTTPException(status_code=429, detail="Too many requests. Try again in a minute.")
    planner = get_planner(settings)
    if planner is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "No model provider is configured. Set LONGCAT_API_KEY (and optionally "
                "DEEPSEEK_API_KEY) on the server."
            ),
        )
    outcome = await planner.run(payload.document, payload.profile)
    if isinstance(outcome, Report):
        return {"report": outcome.model_dump(mode="json"), "message": None}
    return {"report": None, "message": outcome or "No report was produced."}
