"""PII redaction (scaffold)."""

from __future__ import annotations

import re
from dataclasses import dataclass

PATTERNS = [
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "email"),
    (re.compile(r"(?:\+63|0)\s?9\d{2}[\s-]?\d{3}[\s-]?\d{4}"), "phone"),
    (re.compile(r"\b\d{10,}\b"), "account"),
]


@dataclass(frozen=True)
class PIIResult:
    redacted: str
    findings: list[str]


def redact(text: str) -> PIIResult:
    """Redact common PII patterns. This is a placeholder, not a complete DLP."""
    findings: list[str] = []
    redacted = text
    for pattern, label in PATTERNS:
        if pattern.search(redacted):
            findings.append(label)
            redacted = pattern.sub(f"[{label}]", redacted)
    return PIIResult(redacted=redacted, findings=findings)
