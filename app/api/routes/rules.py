"""Rule lookup endpoint (scaffold placeholder)."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(tags=["rules"])


@router.get("/rules")
async def list_rules() -> dict[str, object]:
    """Return an empty rule list until the corpus is loaded."""
    return {"items": [], "note": "Rule corpus not loaded in the scaffold."}
