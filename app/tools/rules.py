"""Rule lookup tool."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.checks import CheckItem, CheckResult, CheckStatus, Citation
from app.tools.base import BaseTool


class RulesInput(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    filters: dict[str, Any] | None = None


class RulesTool(BaseTool):
    name = "lookup_rules"

    def __init__(self, retriever: Any) -> None:
        self.retriever = retriever

    async def run(self, payload: RulesInput) -> CheckResult:
        passages = self.retriever.retrieve(payload.query, top_k=payload.top_k)
        items: list[CheckItem] = []
        citations: list[Citation] = []
        for passage in passages:
            citation = Citation(
                passage_id=str(passage.get("passage_id", "")),
                source=str(passage.get("source", "")),
                section=passage.get("section"),
                quote=str(passage.get("text", ""))[:300],
            )
            citations.append(citation)
            items.append(
                CheckItem(
                    requirement=str(passage.get("passage_id", "")),
                    required=None,
                    found=str(passage.get("text", ""))[:200],
                    result=CheckStatus.PASS,
                    evidence=passage.get("section"),
                    citation=citation,
                )
            )
        status = CheckStatus.PASS if passages else CheckStatus.UNVERIFIABLE
        summary = f"{len(passages)} passage(s) retrieved"
        return CheckResult(
            check=self.name,
            status=status,
            summary=summary,
            items=items,
            citations=citations,
            confidence=0.9,
        )
