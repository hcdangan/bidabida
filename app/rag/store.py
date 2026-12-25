"""Vector store (scaffold)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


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


class LanceDBStore(VectorStore):
    def __init__(self, uri: str, table: str = "rules") -> None:
        self.uri = uri
        self.table = table

    def add(
        self,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadata: list[dict[str, Any]],
    ) -> None:
        raise NotImplementedError("LanceDB integration is not implemented in the scaffold.")

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        raise NotImplementedError("LanceDB integration is not implemented in the scaffold.")
