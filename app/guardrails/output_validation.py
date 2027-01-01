"""Output validation."""

from __future__ import annotations

from typing import Any

DOCUMENT_PREFIX = "tor:"


def _malformed(citation: dict[str, Any]) -> bool:
    return not str(citation.get("passage_id") or "") or not str(citation.get("quote") or "").strip()


def _report_citations(report: dict[str, Any]) -> list[dict[str, Any]]:
    """The RAG citations attached to the report itself."""
    return [c for c in report.get("citations", []) or [] if isinstance(c, dict)]


def _section_citations(report: dict[str, Any]) -> list[dict[str, Any]]:
    """The tool evidence citations attached to the sections."""
    citations: list[dict[str, Any]] = []
    for section in report.get("sections", []) or []:
        if isinstance(section, dict):
            citations.extend(c for c in section.get("citations", []) or [] if isinstance(c, dict))
    return citations


def validate_report(report: dict[str, Any], retrieved_ids: set[str]) -> list[str]:
    """Return a list of issues. An empty list means the report is valid.

    A citation is supported when it points at a passage the retriever returned, or when it is
    document-derived (the ``tor:`` prefix marks a requirement read from the bidding document).
    """
    issues: list[str] = []
    if not report.get("disclaimer"):
        issues.append("missing disclaimer")
    if not str(report.get("summary") or "").strip():
        issues.append("missing summary")
    if not report.get("sections"):
        issues.append("report has no sections")
    for citation in _report_citations(report):
        if _malformed(citation):
            issues.append("malformed citation")
            continue
        passage_id = str(citation.get("passage_id") or "")
        if passage_id.startswith(DOCUMENT_PREFIX):
            continue
        if passage_id not in retrieved_ids:
            issues.append(f"unsupported citation: {passage_id}")
    for citation in _section_citations(report):
        if _malformed(citation):
            issues.append("malformed citation")
    return issues
