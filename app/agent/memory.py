"""Session-scoped memory."""

from __future__ import annotations

from dataclasses import dataclass
from time import monotonic
from typing import Any


@dataclass
class _Entry:
    value: dict[str, Any]
    expires_at: float


class SessionMemory:
    """A small in-memory session store with a TTL.

    No document text or PII should be stored here.
    """

    def __init__(self, ttl_seconds: int = 1800) -> None:
        self.ttl_seconds = ttl_seconds
        self._store: dict[str, _Entry] = {}

    def get(self, session_id: str) -> dict[str, Any]:
        entry = self._store.get(session_id)
        if entry is None or entry.expires_at < monotonic():
            self._store.pop(session_id, None)
            return {}
        return entry.value

    def set(self, session_id: str, value: dict[str, Any]) -> None:
        self._store[session_id] = _Entry(value=value, expires_at=monotonic() + self.ttl_seconds)

    def update(self, session_id: str, **kwargs: Any) -> dict[str, Any]:
        value = self.get(session_id)
        value.update(kwargs)
        self.set(session_id, value)
        return value

    def clear(self, session_id: str) -> None:
        self._store.pop(session_id, None)

    def cleanup(self) -> None:
        now = monotonic()
        for sid in [sid for sid, entry in self._store.items() if entry.expires_at < now]:
            self._store.pop(sid, None)
