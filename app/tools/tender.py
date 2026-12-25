"""Tender compliance check (scaffold)."""

from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel

from app.schemas.checks import CheckResult
from app.tools.base import BaseTool


class TenderInput(BaseModel):
    advertisement_start: date | None = None
    deadline: date | None = None
    evaluation_criteria_disclosed: bool | None = None
    bac_composition: str | None = None
    eligibility_requirements: list[dict[str, Any]] = []
    bid_security_rules: str | None = None


class TenderTool(BaseTool):
    name = "check_tender_compliance"

    async def run(self, payload: TenderInput) -> CheckResult:
        raise NotImplementedError("Tender compliance check is not implemented in the scaffold.")
