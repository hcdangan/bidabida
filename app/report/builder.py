"""Report builder."""

from __future__ import annotations

from datetime import date
from typing import Any

from app.schemas.checks import CheckResult, CheckStatus, Citation
from app.schemas.report import Report, ReportSection, Verdict

DISCLAIMER = (
    "BidaBida is a decision-support tool. It is not legal advice and does not "
    "guarantee eligibility or compliance. Verify the requirements with the BAC "
    "and PhilGEPS before you bid."
)

MAX_QUOTE = 300


def passage_citation(passage: dict[str, Any]) -> Citation | None:
    """Turn a retrieved passage into a citation, or None when it has no id."""
    passage_id = str(passage.get("passage_id") or "")
    if not passage_id:
        return None
    page = passage.get("page")
    section = passage.get("section")
    return Citation(
        passage_id=passage_id,
        source=str(passage.get("source") or ""),
        section=str(section) if section else None,
        page=page if isinstance(page, int) else None,
        quote=str(passage.get("text") or "")[:MAX_QUOTE],
    )


def _dedupe(citations: list[Citation]) -> list[Citation]:
    seen: set[str] = set()
    unique: list[Citation] = []
    for citation in citations:
        if citation.passage_id and citation.passage_id not in seen:
            seen.add(citation.passage_id)
            unique.append(citation)
    return unique


class ReportBuilder:
    """Assemble the cited bid-readiness report from the tool results and the RAG passages."""

    def build(self, results: list[CheckResult], passages: list[dict[str, Any]]) -> Report:
        sections: list[ReportSection] = []
        flags = 0
        needs = 0
        for result in results:
            body = result.summary
            if result.items:
                body += "\n" + "\n".join(
                    f"- {item.requirement}: {item.result.value}"
                    + (f" ({item.evidence})" if item.evidence else "")
                    for item in result.items
                )
            sections.append(
                ReportSection(title=result.check, body=body, citations=result.citations)
            )
            if result.status == CheckStatus.FLAG:
                flags += 1
            elif result.status == CheckStatus.NEEDS_INFO:
                needs += 1

        if flags:
            verdict = Verdict.NOT_ELIGIBLE
        elif needs:
            verdict = Verdict.CONDITIONAL
        else:
            verdict = Verdict.ELIGIBLE

        # The report-level citations are the RAG passages. Each section keeps the tool's own
        # evidence citations, so an empty corpus gives an uncited report rather than a false one.
        citations = _dedupe(
            [citation for passage in passages if (citation := passage_citation(passage))]
        )

        summary = (
            f"{len(results)} check(s) run: {flags} flagged, {needs} need information, "
            f"{len(results) - flags - needs} passed or unverifiable."
        )
        return Report(
            verdict=verdict,
            summary=summary,
            sections=sections,
            citations=citations,
            disclaimer=DISCLAIMER,
            snapshot_date=date.today().isoformat(),
        )


def render_markdown(report: Report) -> str:
    """Render a report as Markdown for the UI and the demo."""
    lines = [f"# {report.verdict.value.upper()}", "", report.summary, ""]
    for section in report.sections:
        lines.append(f"## {section.title}")
        lines.append(section.body)
        lines.append("")
    if report.citations:
        lines.append("## Sources")
        for citation in report.citations:
            origin = citation.source or citation.passage_id
            lines.append(f"- {origin}{f' ({citation.section})' if citation.section else ''}")
        lines.append("")
    lines.append("---")
    lines.append(report.disclaimer)
    return "\n".join(lines)
