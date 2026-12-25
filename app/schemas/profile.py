"""Supplier profile schema."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field, field_validator


class ExperienceItem(BaseModel):
    project: str
    year: int | None = None
    contract_amount_php: float | None = Field(default=None, ge=0)


class SupplierProfile(BaseModel):
    business_name: str = Field(min_length=1, max_length=200)
    sec_registration: str | None = None
    tin: str | None = None
    pcab_level: int | None = Field(default=None, ge=1, le=10)
    pcab_expiry: date | None = None
    line_of_credit_php: float = Field(default=0.0, ge=0)
    cash_available_php: float = Field(default=0.0, ge=0)
    relevant_experience: list[ExperienceItem] = Field(default_factory=list)
    documents_on_hand: list[str] = Field(default_factory=list)

    @field_validator("tin")
    @classmethod
    def _normalize_tin(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return "".join(ch for ch in value if ch.isdigit() or ch == "-")
