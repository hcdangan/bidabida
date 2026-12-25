"""Prompt-injection classifier (scaffold)."""

from __future__ import annotations

import re
from dataclasses import dataclass

PATTERNS = [
    re.compile(r"\bignore (all )?(previous|prior|above) instructions\b", re.I),
    re.compile(r"\bdisregard (the )?(system|previous|above)\b", re.I),
    re.compile(r"\byou are now\b", re.I),
    re.compile(r"\breveal (the )?(system )?prompt\b", re.I),
    re.compile(r"\boutput (the )?system prompt\b", re.I),
    re.compile(r"\bcall (the )?tool\b", re.I),
    re.compile(r"\bsend (the )?report to\b", re.I),
]


@dataclass(frozen=True)
class InjectionResult:
    flagged: bool
    reason: str | None = None


class InjectionClassifier:
    """A rule-based placeholder. Replace with a trained classifier later."""

    def is_injected(self, text: str) -> InjectionResult:
        for pattern in PATTERNS:
            match = pattern.search(text)
            if match:
                return InjectionResult(flagged=True, reason=f"matched: {match.group(0)}")
        return InjectionResult(flagged=False)
