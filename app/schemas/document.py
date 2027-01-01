"""Document and analysis request schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.profile import SupplierProfile


class DocumentInput(BaseModel):
    text: str = Field(default="", description="Extracted document text.")
    filename: str | None = None
    content_type: str | None = None
    page_count: int | None = Field(default=None, ge=0)


class ExtractedField(BaseModel):
    name: str
    value: str | int | float | bool | list[Any] | dict[str, Any] | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: str | None = None


class ExtractedDocument(BaseModel):
    fields: list[ExtractedField] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class AnalyzeRequest(BaseModel):
    document: DocumentInput
    profile: SupplierProfile | None = None
