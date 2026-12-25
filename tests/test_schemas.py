"""Schema tests."""

from __future__ import annotations

from app.schemas.document import AnalyzeRequest, DocumentInput
from app.schemas.profile import SupplierProfile


def test_supplier_profile() -> None:
    profile = SupplierProfile(
        business_name="Acme Construction",
        pcab_level=4,
        line_of_credit_php=500_000,
    )
    assert profile.pcab_level == 4
    assert profile.line_of_credit_php == 500_000


def test_analyze_request() -> None:
    request = AnalyzeRequest(document=DocumentInput(text="hello"), profile=None)
    assert request.document.text == "hello"
    assert request.profile is None
