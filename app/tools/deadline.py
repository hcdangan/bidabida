"""Deadline check (scaffold)."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel

from app.schemas.checks import CheckResult
from app.tools.base import BaseTool


class DeadlineInput(BaseModel):
    advertisement_start: date
    deadline: date
    holidays: list[date] = []
    procurement_type: str = "open_competitive_bidding"


class DeadlineTool(BaseTool):
    name = "check_deadline"

    async def run(self, payload: DeadlineInput) -> CheckResult:
        raise NotImplementedError("Deadline check is not implemented in the scaffold.")
