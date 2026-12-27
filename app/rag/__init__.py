"""Retrieval-augmented generation package."""

from app.rag.embeddings import EmbeddingProvider, FastEmbedProvider
from app.rag.ingest import RulePassage, load_rule_corpus
from app.rag.retriever import HybridRetriever
from app.rag.store import NumpyStore, StoredPassage, VectorStore

__all__ = [
    "EmbeddingProvider",
    "FastEmbedProvider",
    "HybridRetriever",
    "NumpyStore",
    "RulePassage",
    "StoredPassage",
    "VectorStore",
    "load_rule_corpus",
]
