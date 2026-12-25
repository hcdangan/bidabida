"""Output validation (scaffold)."""

from __future__ import annotations

from typing import Any


def validate_report(report: dict[str, Any], retrieved_ids: set[str]) -> list[str]:
    """Return a list of issues. An empty list means the report is valid."""
    issues: list[str] = []
    if not report.get("disclaimer"):
        issues.append("missing disclaimer")
    for citation in report.get("citations", []):
        passage_id = citation.get("passage_id") if isinstance(citation, dict) else None
        if passage_id and passage_id not in retrieved_ids:
            issues.append(f"unsupported citation: {passage_id}")
    return issues
