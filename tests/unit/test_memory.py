"""Session memory tests."""

from __future__ import annotations

import time

from app.agent.memory import SessionMemory


def test_memory_ttl() -> None:
    memory = SessionMemory(ttl_seconds=0.01)
    memory.set("s1", {"a": 1})
    assert memory.get("s1") == {"a": 1}
    time.sleep(0.02)
    assert memory.get("s1") == {}
