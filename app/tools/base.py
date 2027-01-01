"""Base classes for deterministic tools."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.schemas.checks import CheckResult


class BaseTool(ABC):
    """A deterministic check with a typed input and output."""

    name: str = "base"

    @abstractmethod
    async def run(self, payload: Any) -> CheckResult:
        """Run the check and return its cited result."""
