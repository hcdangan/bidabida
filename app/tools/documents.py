"""Document checklist (scaffold)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.schemas.checks import CheckResult
from app.tools.base import BaseTool


class DocumentsInput(BaseModel):
    required: list[dict[str, Any]]
    on_hand: list[dict[str, Any]]


class DocumentsTool(BaseTool):
    name = "check_documents"

    async def run(self, payload: DocumentsInput) -> CheckResult:
        raise NotImplementedError("Document checklist is not implemented in the scaffold.")
