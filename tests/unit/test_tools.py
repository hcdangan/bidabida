"""Tool stub tests."""

from __future__ import annotations

import asyncio

from app.schemas.checks import CheckStatus
from app.tools.eligibility import EligibilityInput, EligibilityTool


def test_eligibility_pass() -> None:
    result = asyncio.run(
        EligibilityTool().run(
            EligibilityInput(
                requirements=[{"type": "pcab_level", "required": 4}],
                profile={"pcab_level": 4},
            )
        )
    )
    assert result.status == CheckStatus.PASS


def test_eligibility_flag() -> None:
    result = asyncio.run(
        EligibilityTool().run(
            EligibilityInput(
                requirements=[{"type": "pcab_level", "required": 7}],
                profile={"pcab_level": 4},
            )
        )
    )
    assert result.status == CheckStatus.FLAG
