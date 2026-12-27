"""Deadline check."""

from __future__ import annotations

from datetime import date, timedelta

from pydantic import BaseModel

from app.schemas.checks import CheckItem, CheckResult, CheckStatus, Citation
from app.tools.base import BaseTool


class DeadlineInput(BaseModel):
    advertisement_start: date
    deadline: date
    holidays: list[date] = []
    procurement_type: str = "open_competitive_bidding"


class DeadlineTool(BaseTool):
    name = "check_deadline"
    minimum_ad_days = 15

    async def run(self, payload: DeadlineInput) -> CheckResult:
        calendar_days = (payload.deadline - payload.advertisement_start).days
        holidays = set(payload.holidays)
        business_days = self._business_days(payload.advertisement_start, payload.deadline, holidays)
        ad_period_ok = calendar_days >= self.minimum_ad_days
        deadline_ok = payload.deadline >= payload.advertisement_start
        status = CheckStatus.PASS if ad_period_ok and deadline_ok else CheckStatus.FLAG
        items = [
            CheckItem(
                requirement="advertisement_period",
                required=self.minimum_ad_days,
                found=calendar_days,
                result=CheckStatus.PASS if ad_period_ok else CheckStatus.FLAG,
                evidence=f"{calendar_days} calendar days",
                citation=Citation(
                    passage_id="irr:advertisement",
                    source="RA 9184/IRR",
                    section="advertisement",
                    quote="minimum advertisement period",
                ),
            ),
            CheckItem(
                requirement="business_days",
                required=None,
                found=business_days,
                result=CheckStatus.PASS,
                evidence=f"{business_days} business days",
                citation=Citation(
                    passage_id="holiday:2026",
                    source="PH holiday calendar",
                    section="2026",
                    quote="public holidays",
                ),
            ),
        ]
        summary = (
            f"{calendar_days} calendar days, {business_days} business days; "
            f"ad period {'ok' if ad_period_ok else 'below minimum'}"
        )
        return CheckResult(
            check=self.name,
            status=status,
            summary=summary,
            items=items,
            citations=[i.citation for i in items if i.citation],
            confidence=0.95,
        )

    def _business_days(self, start: date, end: date, holidays: set[date]) -> int:
        count = 0
        day = start
        while day <= end:
            if day.weekday() < 5 and day not in holidays:
                count += 1
            day += timedelta(days=1)
        return count
