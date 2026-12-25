"""Rule lookup tool (scaffold)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.checks import CheckResult
from app.tools.base import BaseTool


class RulesInput(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    filters: dict[str, Any] | None = None


class RulesTool(BaseTool):
    name = "lookup_rules"

    async def run(self, payload: RulesInput) -> CheckResult:
        raise NotImplementedError("Rule lookup is not implemented in the scaffold.")
