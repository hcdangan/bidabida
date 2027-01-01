"""Composition root: build the planner, the model router, the tools, and the retriever."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from typing import Any

from pydantic import SecretStr

from app.agent.planner import Planner
from app.agent.router import ModelRouter
from app.config import Settings
from app.models.deepseek import DeepSeekProvider
from app.models.longcat import LongCatProvider
from app.report.builder import ReportBuilder
from app.tools.capacity import CapacityTool
from app.tools.deadline import DeadlineTool
from app.tools.documents import DocumentsTool
from app.tools.eligibility import EligibilityTool
from app.tools.rules import RulesTool
from app.tools.tender import TenderTool

MAX_CORPUS_PASSAGES = 200


class EmptyRetriever:
    """A retriever for when the rule corpus is not embedded (fastembed is optional)."""

    def retrieve(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        return []


def has_secret(value: SecretStr | None) -> bool:
    """A blank value in .env means the provider is not configured."""
    return value is not None and bool(value.get_secret_value().strip())


def build_model_router(settings: Settings) -> ModelRouter | None:
    """LongCat is primary; DeepSeek takes over when it is configured."""
    providers: list[Any] = []
    if has_secret(settings.longcat_api_key):
        providers.append(LongCatProvider(settings))
    if has_secret(settings.deepseek_api_key):
        providers.append(DeepSeekProvider(settings))
    if not providers:
        return None
    fallback = providers[1] if len(providers) > 1 else providers[0]
    return ModelRouter(primary=providers[0], fallback=fallback)


def load_holidays(path: Path) -> list[date]:
    """Read the Philippine holiday calendar the deadline check counts against."""
    if not path.exists():
        return []
    holidays: list[date] = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            raw = (row.get("date") or "").strip()
            try:
                holidays.append(date.fromisoformat(raw))
            except ValueError:
                continue
    return holidays


def build_retriever(rule_dir: Path) -> Any:
    """Embed the rule corpus once; fall back to no retrieval when that is not possible."""
    from app.rag.embeddings import FastEmbedProvider
    from app.rag.ingest import load_rule_corpus
    from app.rag.retriever import HybridRetriever
    from app.rag.store import NumpyStore

    passages = load_rule_corpus(rule_dir)[:MAX_CORPUS_PASSAGES] if rule_dir.is_dir() else []
    if not passages:
        return EmptyRetriever()
    embedder = FastEmbedProvider()
    store = NumpyStore()
    try:
        embeddings = embedder.embed([passage.text for passage in passages])
    except Exception:  # fastembed or its model download is unavailable
        return EmptyRetriever()
    if not embeddings:
        return EmptyRetriever()
    store.add(
        [passage.passage_id for passage in passages],
        [passage.text for passage in passages],
        embeddings,
        [{"source": passage.source, "section": passage.section} for passage in passages],
    )
    return HybridRetriever(embedder, store)


def build_tools(retriever: Any) -> dict[str, Any]:
    """The six deterministic tools; `lookup_rules` is the RAG-backed one."""
    return {
        "check_eligibility": EligibilityTool(),
        "check_deadline": DeadlineTool(),
        "check_documents": DocumentsTool(),
        "check_budget_capacity": CapacityTool(),
        "check_tender_compliance": TenderTool(),
        "lookup_rules": RulesTool(retriever),
    }


def build_planner(settings: Settings) -> Planner | None:
    """Wire the workflow, or return None when no model provider is configured."""
    router = build_model_router(settings)
    if router is None:
        return None
    retriever = build_retriever(settings.rule_dir)
    return Planner(
        model_router=router,
        tools=build_tools(retriever),
        retriever=retriever,
        report_builder=ReportBuilder(),
        holidays=load_holidays(settings.rule_dir / "PH_holidays_2026.csv"),
    )


_planner: Planner | None = None
_initialized = False


def get_planner(settings: Settings) -> Planner | None:
    """Return the process-wide planner, building it on first use."""
    global _planner, _initialized
    if not _initialized:
        _planner = build_planner(settings)
        _initialized = True
    return _planner


def reset_planner() -> None:
    """Forget the cached planner. Used by tests and by a settings reload."""
    global _planner, _initialized
    _planner = None
    _initialized = False
