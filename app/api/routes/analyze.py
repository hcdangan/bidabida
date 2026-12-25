"""Analyze endpoint (scaffold placeholder)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.document import AnalyzeRequest

router = APIRouter(tags=["analyze"])


@router.post("/analyze")
async def analyze(payload: AnalyzeRequest) -> dict:
    """Placeholder for the bid-readiness analysis flow."""
    raise HTTPException(
        status_code=501,
        detail="The analysis pipeline is not implemented yet. This is a scaffold.",
    )
