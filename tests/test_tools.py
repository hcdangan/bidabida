"""Tool stubs tests."""

from __future__ import annotations

import asyncio

import pytest

from app.tools.eligibility import EligibilityInput, EligibilityTool


def test_eligibility_not_implemented() -> None:
    async def run() -> None:
        with pytest.raises(NotImplementedError):
            await EligibilityTool().run(EligibilityInput(requirements=[], profile={}))

    asyncio.run(run())
