"""SQLite persistence helpers."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class SQLiteStore:
    """A minimal SQLite store for usage counters and other metadata."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _init(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS usage (
                    key TEXT PRIMARY KEY,
                    tokens INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def record(self, key: str, tokens: int) -> int:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO usage(key, tokens) VALUES(?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    tokens = tokens + excluded.tokens,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (key, tokens),
            )
            row = conn.execute("SELECT tokens FROM usage WHERE key = ?", (key,)).fetchone()
        return int(row[0]) if row else 0

    def usage(self, key: str) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT tokens FROM usage WHERE key = ?", (key,)).fetchone()
        return int(row[0]) if row else 0
