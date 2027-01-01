#!/usr/bin/env python3
"""Offline retrieval evaluation over the golden dataset.

This runs the production retrieval code path (``HybridRetriever``: vector search plus a
lexical scorer, fused with reciprocal rank fusion) against ``evals/rag_golden.csv``.

It uses a deterministic hashing embedder instead of fastembed so the run needs no model
download and no API key. That makes it a reproducible **baseline**, not the final
evaluation: the final numbers come from LangSmith/Ragas/DeepEval against the live model.

Usage:
    python evals/run_retrieval_eval.py [--top-k 5] [--out-dir evals/results]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.rag.embeddings import EmbeddingProvider  # noqa: E402
from app.rag.ingest import load_rule_corpus, tokenize  # noqa: E402
from app.rag.retriever import HybridRetriever  # noqa: E402
from app.rag.store import NumpyStore  # noqa: E402

GOLDEN = ROOT / "evals" / "rag_golden.csv"
RULE_DIR = ROOT / "data" / "rules"


class HashingEmbedder(EmbeddingProvider):
    """A deterministic bag-of-words hashing embedder. No model, no download."""

    dimension = 384

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            vector = [0.0] * self.dimension
            for token in tokenize(text):
                digest = hashlib.md5(token.encode("utf-8")).hexdigest()
                index = int(digest, 16) % self.dimension
                vector[index] += 1.0
            norm = math.sqrt(sum(value * value for value in vector)) or 1.0
            vectors.append([value / norm for value in vector])
        return vectors


def build_retriever() -> HybridRetriever:
    passages = load_rule_corpus(RULE_DIR)
    embedder = HashingEmbedder()
    store = NumpyStore()
    store.add(
        [passage.passage_id for passage in passages],
        [passage.text for passage in passages],
        embedder.embed([passage.text for passage in passages]),
        [{"source": passage.source, "section": passage.section} for passage in passages],
    )
    return HybridRetriever(embedder, store)


def split_gold(citation: str) -> tuple[str, str]:
    source, _, section = citation.partition("#")
    return source.strip(), section.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "evals" / "results")
    args = parser.parse_args()

    if not GOLDEN.exists():
        print(f"missing golden dataset: {GOLDEN}")
        return 2

    retriever = build_retriever()
    rows = list(csv.DictReader(GOLDEN.open(encoding="utf-8")))
    results: list[dict[str, object]] = []
    hits = 0
    reciprocal_rank = 0.0

    for row in rows:
        gold_source, gold_section = split_gold(row["gold_citation"])
        passages = retriever.retrieve(row["question"], top_k=args.top_k)
        rank = 0
        for position, passage in enumerate(passages, start=1):
            if passage.get("source") == gold_source and passage.get("section") == gold_section:
                rank = position
                break
        hit = rank > 0
        hits += int(hit)
        reciprocal_rank += 1.0 / rank if hit else 0.0
        results.append(
            {
                "id": row["id"],
                "category": row["category"],
                "gold": row["gold_citation"],
                "hit_at_k": hit,
                "rank": rank,
                "top1_source": passages[0].get("source", "") if passages else "",
                "top1_section": passages[0].get("section", "") if passages else "",
            }
        )

    total = len(results)
    hit_rate = hits / total if total else 0.0
    mrr = reciprocal_rank / total if total else 0.0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = args.out_dir / "retrieval_baseline.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    md_path = args.out_dir / "retrieval_baseline.md"
    lines = [
        "# Retrieval baseline",
        "",
        "Offline retrieval evaluation of the rule corpus against the golden dataset.",
        "",
        f"- Corpus: `{RULE_DIR.relative_to(ROOT)}` (working rule corpus)",
        f"- Questions: {total}",
        "- Retriever: `HybridRetriever` (hashing-embedder vector search + lexical scorer, RRF fusion)",
        f"- Top-k: {args.top_k}",
        "",
        f"**hit@{args.top_k}: {hit_rate:.3f}** ({hits}/{total}) · **MRR: {mrr:.3f}**",
        "",
        "This is a reproducible baseline with no model call. It is not the final evaluation.",
        "",
        "| id | category | hit@k | rank | gold |",
        "|---|---|---|---|---|",
    ]
    for result in results:
        lines.append(
            f"| {result['id']} | {result['category']} | {result['hit_at_k']} | "
            f"{result['rank']} | {result['gold']} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"hit@{args.top_k}: {hit_rate:.3f} ({hits}/{total})  MRR: {mrr:.3f}")
    print(f"wrote {csv_path.relative_to(ROOT)} and {md_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
