"""Report builder (scaffold)."""

from __future__ import annotations

from typing import Any

from app.schemas.report import Report


class ReportBuilder:
    def build(self, extracted: Any, results: list[Any], citations: list[Any]) -> Report:
        raise NotImplementedError("Report builder is not implemented in the scaffold.")


def render_markdown(report: Report) -> str:
    raise NotImplementedError("Markdown rendering is not implemented in the scaffold.")
