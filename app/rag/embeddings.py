"""Embedding provider."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class EmbeddingProvider(ABC):
    dimension: int = 384

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class FastEmbedProvider(EmbeddingProvider):
    model_name = "BAAI/bge-small-en-v1.5"
    dimension = 384

    def __init__(self) -> None:
        self._model = None

    def _load(self) -> Any:
        if self._model is None:
            from fastembed import TextEmbedding  # type: ignore[import-not-found]

            self._model = TextEmbedding(model_name=self.model_name)
        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        model = self._load()
        vectors = model.embed(texts)
        return [[float(x) for x in vector] for vector in vectors]
