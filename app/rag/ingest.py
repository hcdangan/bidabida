"""Rule corpus ingestion."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RulePassage:
    passage_id: str
    source: str
    section: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


def load_rule_corpus(path: Path) -> list[RulePassage]:
    """Load Markdown rule files and split them by headings."""
    passages: list[RulePassage] = []
    for file in sorted(path.glob("*.md")):
        if file.name.lower() == "readme.md":
            continue
        text = file.read_text(encoding="utf-8", errors="replace")
        current_section = "general"
        buffer: list[str] = []
        for line in text.splitlines():
            if line.startswith("## "):
                if buffer:
                    passages.append(
                        RulePassage(
                            passage_id=f"{file.stem}:{current_section}:{len(passages)}",
                            source=file.name,
                            section=current_section,
                            text="\n".join(buffer).strip(),
                            metadata={"source": file.name, "section": current_section},
                        )
                    )
                current_section = line[3:].strip()
                buffer = []
            else:
                buffer.append(line)
        if buffer:
            passages.append(
                RulePassage(
                    passage_id=f"{file.stem}:{current_section}:{len(passages)}",
                    source=file.name,
                    section=current_section,
                    text="\n".join(buffer).strip(),
                    metadata={"source": file.name, "section": current_section},
                )
            )
    return [p for p in passages if p.text]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())
