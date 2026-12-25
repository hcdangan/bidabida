"""Budget and capacity check (scaffold)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.checks import CheckResult
from app.tools.base import BaseTool


class CapacityInput(BaseModel):
    abc_php: float = Field(ge=0)
    bid_security_php: float = Field(ge=0)
    performance_security_php: float = Field(ge=0)
    line_of_credit_php: float = Field(ge=0)
    cash_available_php: float = Field(default=0.0, ge=0)


class CapacityTool(BaseTool):
    name = "check_budget_capacity"

    async def run(self, payload: CapacityInput) -> CheckResult:
        raise NotImplementedError("Capacity check is not implemented in the scaffold.")
