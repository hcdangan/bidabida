"""Tender compliance check."""

from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel

from app.schemas.checks import CheckItem, CheckResult, CheckStatus, Citation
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
    minimum_ad_days = 15

    async def run(self, payload: TenderInput) -> CheckResult:
        items: list[CheckItem] = []
        if payload.advertisement_start and payload.deadline:
            days = (payload.deadline - payload.advertisement_start).days
            ok = days >= self.minimum_ad_days
            items.append(
                CheckItem(
                    requirement="advertisement_period",
                    required=self.minimum_ad_days,
                    found=days,
                    result=CheckStatus.PASS if ok else CheckStatus.FLAG,
                    evidence=f"{days} days",
                    citation=Citation(
                        passage_id="irr:advertisement",
                        source="RA 9184/IRR",
                        section="advertisement",
                        quote="minimum advertisement period",
                    ),
                )
            )
        if payload.evaluation_criteria_disclosed is not None:
            ok = payload.evaluation_criteria_disclosed
            items.append(
                CheckItem(
                    requirement="evaluation_criteria",
                    required=True,
                    found=ok,
                    result=CheckStatus.PASS if ok else CheckStatus.FLAG,
                    evidence="disclosed" if ok else "not disclosed",
                    citation=Citation(
                        passage_id="irr:evaluation",
                        source="RA 9184/IRR",
                        section="evaluation",
                        quote="evaluation criteria must be disclosed",
                    ),
                )
            )
        if payload.bac_composition is not None:
            ok = bool(payload.bac_composition.strip())
            items.append(
                CheckItem(
                    requirement="bac_composition",
                    required=True,
                    found=payload.bac_composition,
                    result=CheckStatus.PASS if ok else CheckStatus.FLAG,
                    evidence="present" if ok else "missing",
                    citation=Citation(
                        passage_id="irr:bac",
                        source="RA 9184/IRR",
                        section="BAC",
                        quote="BAC composition",
                    ),
                )
            )
        if payload.bid_security_rules is not None:
            ok = bool(payload.bid_security_rules.strip())
            items.append(
                CheckItem(
                    requirement="bid_security_rules",
                    required=True,
                    found=payload.bid_security_rules,
                    result=CheckStatus.PASS if ok else CheckStatus.FLAG,
                    evidence="present" if ok else "missing",
                    citation=Citation(
                        passage_id="irr:bid_security",
                        source="RA 9184/IRR",
                        section="bid security",
                        quote="bid security rules",
                    ),
                )
            )
        flags = [i for i in items if i.result == CheckStatus.FLAG]
        status = CheckStatus.FLAG if flags else CheckStatus.PASS
        summary = f"{len(flags)} tender compliance flag(s)"
        return CheckResult(
            check=self.name,
            status=status,
            summary=summary,
            items=items,
            citations=[i.citation for i in items if i.citation],
            confidence=0.9,
        )
