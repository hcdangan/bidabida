"""Document checklist."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from pydantic import BaseModel

from app.schemas.checks import CheckItem, CheckResult, CheckStatus, Citation
from app.tools.base import BaseTool


class DocumentsInput(BaseModel):
    required: list[dict[str, Any]]
    on_hand: list[dict[str, Any]]


class DocumentsTool(BaseTool):
    name = "check_documents"

    async def run(self, payload: DocumentsInput) -> CheckResult:
        on_hand = {d.get("document"): d for d in payload.on_hand}
        today = date.today()
        items: list[CheckItem] = []
        for req in payload.required:
            name = str(req.get("document", "document"))
            found = on_hand.get(name)
            if not found:
                status = CheckStatus.FLAG
                evidence = "missing"
            else:
                valid = found.get("valid_until")
                if valid:
                    valid_date = date.fromisoformat(str(valid))
                    if valid_date < today:
                        status = CheckStatus.FLAG
                        evidence = f"expired {valid}"
                    elif valid_date <= today + timedelta(days=30):
                        status = CheckStatus.NEEDS_INFO
                        evidence = f"expiring {valid}"
                    else:
                        status = CheckStatus.PASS
                        evidence = f"valid until {valid}"
                else:
                    status = CheckStatus.PASS
                    evidence = "on hand"
            items.append(
                CheckItem(
                    requirement=name,
                    required=None,
                    found=name if found else None,
                    result=status,
                    evidence=evidence,
                    citation=Citation(
                        passage_id=f"tor:doc:{name}",
                        source="TOR",
                        section="documents",
                        quote=f"{name} required",
                    ),
                )
            )
        flags = [i for i in items if i.result == CheckStatus.FLAG]
        status = CheckStatus.FLAG if flags else CheckStatus.PASS
        summary = f"{len(items) - len(flags)} ready, {len(flags)} missing/expired"
        return CheckResult(
            check=self.name,
            status=status,
            summary=summary,
            items=items,
            citations=[i.citation for i in items if i.citation],
            confidence=0.9,
        )
