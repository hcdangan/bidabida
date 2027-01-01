# Evaluation

The golden dataset is the evaluation spine. It is stored here as CSV/JSON/YAML, imported into LangSmith, and exported back to `evals/results/`.

- `rag_golden.csv` — 24 questions, reference answers, gold citations, expected behavior.
- `scenarios.csv` — 20 core scenarios plus fallback and abuse/injection scenarios.
- `prompt_variants.yaml` — A/B/C prompt variants.
- `judge_prompt.md` — the LangSmith judge prompt.
- `run_retrieval_eval.py` — offline retrieval baseline over `rag_golden.csv` (no model, no API key). Writes `results/retrieval_baseline.csv` and `results/retrieval_baseline.md`.
- `run_ragas.py`, `run_deepeval.py`, `run_promptfoo.py` — live-model batch eval entrypoints (still stubs).
- `results/` — exported traces, screenshots, and result tables.

The golden dataset is filled: 24 RAG questions in `rag_golden.csv` and 20 scenarios in `scenarios.csv`. `prompt_variants.yaml` still references prompt files that do not exist yet.

Run the offline retrieval baseline with:

```bash
.venv/Scripts/python evals/run_retrieval_eval.py
```

Current result: `hit@5` 0.917 (22/24), MRR 0.889. The two misses are the PhilGEPS questions: the PhilGEPS notes are a single short section, so the RA 9184 passages outrank them. Expand `data/rules/philgeps.md` before the live-model run.
