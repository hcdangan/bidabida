"""Token quota tracker (scaffold)."""

from __future__ import annotations


class QuotaTracker:
    def __init__(self) -> None:
        self._usage: dict[str, int] = {}

    def check(self, key: str, limit: int) -> bool:
        return self._usage.get(key, 0) < limit

    def record(self, key: str, tokens: int) -> int:
        self._usage[key] = self._usage.get(key, 0) + tokens
        return self._usage[key]

    def usage(self, key: str) -> int:
        return self._usage.get(key, 0)
