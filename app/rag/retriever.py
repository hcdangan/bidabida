"""Hybrid retriever (scaffold)."""

from __future__ import annotations

from typing import Any

from app.rag.embeddings import EmbeddingProvider
from app.rag.store import VectorStore


class HybridRetriever:
    def __init__(self, embedder: EmbeddingProvider, store: VectorStore) -> None:
        self.embedder = embedder
        self.store = store

    def retrieve(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        raise NotImplementedError("Hybrid retrieval is not implemented in the scaffold.")
