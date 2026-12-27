"""Eligibility check."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.schemas.checks import CheckItem, CheckResult, CheckStatus, Citation
from app.tools.base import BaseTool


class EligibilityInput(BaseModel):
    requirements: list[dict[str, Any]]
    profile: dict[str, Any]


class EligibilityTool(BaseTool):
    name = "check_eligibility"

    async def run(self, payload: EligibilityInput) -> CheckResult:
        items: list[CheckItem] = []
        for req in payload.requirements:
            rtype = str(req.get("type", "other"))
            required = req.get("required")
            found = payload.profile.get(rtype)
            result, evidence = self._compare(rtype, required, found)
            items.append(
                CheckItem(
                    requirement=rtype,
                    required=str(required) if required is not None else None,
                    found=str(found) if found is not None else None,
                    result=result,
                    evidence=evidence,
                    citation=Citation(
                        passage_id=f"tor:{rtype}",
                        source="TOR",
                        section="eligibility",
                        quote=f"{rtype} requirement",
                    ),
                )
            )
        flags = [i for i in items if i.result == CheckStatus.FLAG]
        needs = [i for i in items if i.result == CheckStatus.NEEDS_INFO]
        status = (
            CheckStatus.FLAG if flags else CheckStatus.NEEDS_INFO if needs else CheckStatus.PASS
        )
        summary = (
            f"{len(items) - len(flags) - len(needs)} passed, "
            f"{len(flags)} flagged, {len(needs)} need info"
        )
        return CheckResult(
            check=self.name,
            status=status,
            summary=summary,
            items=items,
            citations=[i.citation for i in items if i.citation],
            confidence=0.9,
        )

    def _compare(self, rtype: str, required: Any, found: Any) -> tuple[CheckStatus, str]:
        if found is None:
            return CheckStatus.NEEDS_INFO, "profile value missing"
        if rtype == "pcab_level":
            try:
                ok = int(found) >= int(required)
            except (TypeError, ValueError):
                return CheckStatus.NEEDS_INFO, "invalid PCAB level"
            return (
                CheckStatus.PASS if ok else CheckStatus.FLAG,
                f"PCAB level {found} vs required {required}",
            )
        if rtype in {"sec_registration", "tax_clearance", "audited_financial_statements"}:
            ok = bool(found)
            return (
                CheckStatus.PASS if ok else CheckStatus.FLAG,
                f"{rtype} {'present' if ok else 'missing'}",
            )
        if rtype == "relevant_experience":
            ok = bool(found)
            return (
                CheckStatus.PASS if ok else CheckStatus.NEEDS_INFO,
                "experience present" if ok else "experience missing",
            )
        return CheckStatus.PASS, f"{rtype} present"
