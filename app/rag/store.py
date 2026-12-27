"""Vector store."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class StoredPassage:
    passage_id: str
    text: str
    embedding: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)


class VectorStore(ABC):
    @abstractmethod
    def add(
        self,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadata: list[dict[str, Any]],
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def search(self, query_embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def all_items(self) -> list[StoredPassage]:
        raise NotImplementedError


class NumpyStore(VectorStore):
    """A small in-memory cosine store. No numpy dependency."""

    def __init__(self) -> None:
        self.items: list[StoredPassage] = []

    def add(
        self,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadata: list[dict[str, Any]],
    ) -> None:
        for i, (passage_id, text, embedding) in enumerate(zip(ids, texts, embeddings, strict=True)):
            meta = metadata[i] if i < len(metadata) else {}
            self.items.append(
                StoredPassage(
                    passage_id=passage_id,
                    text=text,
                    embedding=embedding,
                    metadata=meta,
                )
            )

    def all_items(self) -> list[StoredPassage]:
        return self.items

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        scored = []
        for item in self.items:
            score = _cosine(query_embedding, item.embedding)
            scored.append(
                {
                    "passage_id": item.passage_id,
                    "text": item.text,
                    "score": score,
                    "source": item.metadata.get("source", ""),
                    "section": item.metadata.get("section", ""),
                    "page": item.metadata.get("page"),
                }
            )
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)
