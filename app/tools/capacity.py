"""Budget and capacity check."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.checks import CheckItem, CheckResult, CheckStatus, Citation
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
        available = payload.cash_available_php + payload.line_of_credit_php
        bid_gap = payload.bid_security_php - available
        perf_gap = payload.performance_security_php - payload.line_of_credit_php
        items = [
            CheckItem(
                requirement="bid_security",
                required=payload.bid_security_php,
                found=available,
                result=CheckStatus.FLAG if bid_gap > 0 else CheckStatus.PASS,
                evidence=f"gap {bid_gap:.2f}",
                citation=Citation(
                    passage_id="tor:bid_security",
                    source="TOR",
                    section="bid security",
                    quote="bid security amount",
                ),
            ),
            CheckItem(
                requirement="performance_security",
                required=payload.performance_security_php,
                found=payload.line_of_credit_php,
                result=CheckStatus.FLAG if perf_gap > 0 else CheckStatus.PASS,
                evidence=f"gap {perf_gap:.2f}",
                citation=Citation(
                    passage_id="irr:performance_security",
                    source="RA 9184/IRR",
                    section="performance security",
                    quote="performance security rate",
                ),
            ),
        ]
        flags = [i for i in items if i.result == CheckStatus.FLAG]
        status = CheckStatus.FLAG if flags else CheckStatus.PASS
        summary = f"bid gap {bid_gap:.2f}; performance gap {perf_gap:.2f}"
        return CheckResult(
            check=self.name,
            status=status,
            summary=summary,
            items=items,
            citations=[i.citation for i in items if i.citation],
            confidence=0.9,
        )
