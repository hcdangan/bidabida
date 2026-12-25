# Evaluation

The golden dataset is the evaluation spine. It is stored here as CSV/JSON/YAML, imported into LangSmith, and exported back to `evals/results/`.

- `rag_golden.csv` — 24 questions, reference answers, gold citations, expected behavior.
- `scenarios.csv` — 20 core scenarios plus fallback and abuse/injection scenarios.
- `prompt_variants.yaml` — A/B/C prompt variants.
- `judge_prompt.md` — the LangSmith judge prompt.
- `run_ragas.py`, `run_deepeval.py`, `run_promptfoo.py` — batch eval entrypoints (stubs).
- `results/` — exported traces, screenshots, and result tables.

The files in this directory are templates. Fill the 24 questions and 20 scenarios before the final evaluation.
