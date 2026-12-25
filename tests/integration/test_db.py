"""SQLite integration tests."""

from __future__ import annotations

from pathlib import Path

from app.persistence.sqlite import SQLiteStore


def test_sqlite_store(tmp_path: Path) -> None:
    store = SQLiteStore(tmp_path / "test.sqlite3")
    assert store.record("session-a", 10) == 10
    assert store.record("session-a", 5) == 15
    assert store.usage("session-a") == 15
    assert store.usage("session-b") == 0
