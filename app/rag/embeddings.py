"""Embedding provider (scaffold)."""

from __future__ import annotations

from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class FastEmbedProvider(EmbeddingProvider):
    model_name = "BAAI/bge-small-en-v1.5"

    def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("fastembed integration is not implemented in the scaffold.")
