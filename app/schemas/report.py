"""Report schema."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field

from app.schemas.checks import Citation


class Verdict(StrEnum):
    ELIGIBLE = "eligible"
    CONDITIONAL = "conditional"
    NOT_ELIGIBLE = "not_eligible"
    NEEDS_INFO = "needs_info"


class ReportSection(BaseModel):
    title: str
    body: str
    citations: list[Citation] = Field(default_factory=list)


class Report(BaseModel):
    verdict: Verdict
    summary: str
    sections: list[ReportSection] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    disclaimer: str
    snapshot_date: str | None = None
