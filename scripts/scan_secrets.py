#!/usr/bin/env python3
"""Scan the repository for common secrets and private keys."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "requirements",
    "preview",
}
SKIP_SUFFIXES = {
    ".pyc",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".pdf",
    ".docx",
    ".lock",
    ".sqlite3",
    ".zip",
    ".tar",
    ".gz",
}

PATTERNS = [
    (re.compile(r"-----BEGIN (OPENSSH|RSA|EC|DSA|PGP) PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "OpenAI-style key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b"), "GitHub token"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "Slack token"),
    (
        re.compile(
            r"(?m)^\s*(LONGCAT|DEEPSEEK|LANGSMITH|OPENAI|ANTHROPIC)_API_KEY\s*=\s*[^\s]{8,}\b"
        ),
        "provider API key",
    ),
    (
        re.compile(r"(?m)^\s*SECRET_KEY\s*=\s*(?!replace|change|dev-only|<)[^\s]{16,}\b"),
        "secret key",
    ),
]


def main() -> int:
    findings: list[tuple[str, int, str]] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern, label in PATTERNS:
                if pattern.search(line):
                    findings.append((rel.as_posix(), lineno, label))
    if findings:
        for rel, lineno, label in findings:
            print(f"FAIL {rel}:{lineno}: {label}")
        print(f"\n{len(findings)} secret finding(s).")
        return 1
    print("No secrets found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
