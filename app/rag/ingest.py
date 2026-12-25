"""Rule corpus ingestion (scaffold)."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def load_rule_corpus(path: Path) -> list[dict[str, Any]]:
    raise NotImplementedError("Rule corpus ingestion is not implemented in the scaffold.")
