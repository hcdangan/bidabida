"""In-memory sliding-window rate limiter."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from time import monotonic


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    remaining: int
    reset_after: float


class RateLimiter:
    def __init__(self, max_per_minute: int = 60, window_seconds: float = 60.0) -> None:
        self.max_per_minute = max(1, max_per_minute)
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = {}

    def check(self, key: str) -> RateLimitResult:
        now = monotonic()
        hits = self._hits.setdefault(key, deque())
        while hits and now - hits[0] >= self.window_seconds:
            hits.popleft()
        if len(hits) >= self.max_per_minute:
            reset_after = max(0.0, self.window_seconds - (now - hits[0]))
            return RateLimitResult(allowed=False, remaining=0, reset_after=reset_after)
        hits.append(now)
        return RateLimitResult(
            allowed=True,
            remaining=self.max_per_minute - len(hits),
            reset_after=0.0,
        )
