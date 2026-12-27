"""Hybrid lexical + vector retriever."""

from __future__ import annotations

from typing import Any

from app.rag.embeddings import EmbeddingProvider
from app.rag.ingest import tokenize
from app.rag.store import VectorStore


class HybridRetriever:
    def __init__(self, embedder: EmbeddingProvider, store: VectorStore) -> None:
        self.embedder = embedder
        self.store = store

    def retrieve(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        query_vector = self.embedder.embed([query])[0]
        vector_results = self.store.search(query_vector, top_k=top_k * 2)
        lexical_results = self._lexical(query, top_k=top_k * 2)
        fused = self._rrf(vector_results, lexical_results)
        return fused[:top_k]

    def _lexical(self, query: str, top_k: int) -> list[dict[str, Any]]:
        query_tokens = set(tokenize(query))
        if not query_tokens:
            return []
        scored = []
        for item in self.store.all_items():
            tokens = set(tokenize(item.text))
            if not tokens:
                continue
            score = len(query_tokens & tokens) / len(query_tokens)
            if score > 0:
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

    def _rrf(
        self,
        vector_results: list[dict[str, Any]],
        lexical_results: list[dict[str, Any]],
        k: int = 60,
    ) -> list[dict[str, Any]]:
        scores: dict[str, float] = {}
        merged: dict[str, dict[str, Any]] = {}
        for rank, item in enumerate(vector_results):
            pid = item["passage_id"]
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (k + rank + 1)
            merged[pid] = item
        for rank, item in enumerate(lexical_results):
            pid = item["passage_id"]
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (k + rank + 1)
            merged.setdefault(pid, item)
        ranked = sorted(merged.values(), key=lambda x: scores.get(x["passage_id"], 0), reverse=True)
        for item in ranked:
            item["score"] = scores.get(item["passage_id"], 0.0)
        return ranked
