"""Eligibility check (scaffold)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.schemas.checks import CheckResult
from app.tools.base import BaseTool


class EligibilityInput(BaseModel):
    requirements: list[dict[str, Any]]
    profile: dict[str, Any]


class EligibilityTool(BaseTool):
    name = "check_eligibility"

    async def run(self, payload: EligibilityInput) -> CheckResult:
        raise NotImplementedError("Eligibility check is not implemented in the scaffold.")
