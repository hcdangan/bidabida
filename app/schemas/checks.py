"""Common check result schemas."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class CheckStatus(StrEnum):
    PASS = "pass"
    FLAG = "flag"
    NEEDS_INFO = "needs_info"
    UNVERIFIABLE = "unverifiable"


class Citation(BaseModel):
    passage_id: str
    source: str
    section: str | None = None
    page: int | None = None
    quote: str


class CheckItem(BaseModel):
    requirement: str
    required: str | int | float | None = None
    found: str | int | float | None = None
    result: CheckStatus
    evidence: str | None = None
    citation: Citation | None = None


class CheckResult(BaseModel):
    check: str
    status: CheckStatus
    summary: str
    items: list[CheckItem] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    notes: str | None = None
