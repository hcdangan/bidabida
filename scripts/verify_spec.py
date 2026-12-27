#!/usr/bin/env python3
"""Verify that the repository matches the intended BidaBida plan and contract.

This is a structural gate, not a test of behaviour. It checks that the
architecture, constraints, deployment, evaluation, and safety decisions are
present in the repository. Use --strict to also fail on items that are still
pending (golden dataset counts, implemented tools, eval results, demo video).
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "AGENTS.md",
    "HANDOVER.md",
    "README.md",
    "LICENSE",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-core.txt",
    "requirements.lock",
    "Dockerfile",
    "docker-compose.yml",
    ".env.example",
    ".dockerignore",
    "Makefile",
    "docs/runbook.md",
    "docs/decisions.md",
    "docs/branch-protection.md",
    "deploy/proxy/docker-compose.yml",
    "deploy/proxy/Caddyfile",
    "DEPLOYMENT.md",
    "docs/architecture/bidabida_architecture.png",
    "docs/preview/BidaBida_Capstone_Project_Documentation_v2.0.pdf",
    "BidaBida_Capstone_Project_Documentation_v2.0.docx",
    "app/main.py",
    "app/config.py",
    "app/logging.py",
    "app/telemetry.py",
    "app/agent/router.py",
    "app/agent/memory.py",
    "app/agent/planner.py",
    "app/models/base.py",
    "app/models/longcat.py",
    "app/models/deepseek.py",
    "app/tools/base.py",
    "app/tools/eligibility.py",
    "app/tools/deadline.py",
    "app/tools/documents.py",
    "app/tools/capacity.py",
    "app/tools/tender.py",
    "app/tools/rules.py",
    "app/rag/embeddings.py",
    "app/rag/store.py",
    "app/rag/retriever.py",
    "app/rag/ingest.py",
    "app/prompts/extraction.py",
    "app/prompts/synthesis.py",
    "app/prompts/guardrail.py",
    "app/schemas/document.py",
    "app/schemas/profile.py",
    "app/schemas/checks.py",
    "app/schemas/report.py",
    "app/report/builder.py",
    "app/guardrails/input_validation.py",
    "app/guardrails/injection.py",
    "app/guardrails/pii.py",
    "app/guardrails/output_validation.py",
    "app/guardrails/rate_limit.py",
    "app/guardrails/quotas.py",
    "app/persistence/sqlite.py",
    "app/ui/gradio_app.py",
    "app/templates/index.html",
    "evals/rag_golden.csv",
    "evals/scenarios.csv",
    "evals/prompt_variants.yaml",
    "evals/judge_prompt.md",
    "evals/run_ragas.py",
    "evals/run_deepeval.py",
    "evals/run_promptfoo.py",
    "tests/unit/test_schemas.py",
    "tests/unit/test_tools.py",
    "tests/unit/test_guardrails.py",
    "tests/unit/test_router.py",
    "tests/unit/test_memory.py",
    "tests/unit/test_planner.py",
    "tests/integration/test_api.py",
    "tests/integration/test_db.py",
    "tests/e2e/test_live.py",
    "scripts/verify_spec.py",
    "scripts/scan_secrets.py",
    "scripts/apply-branch-protection.sh",
    "scripts/deploy.sh",
    ".github/workflows/ci.yml",
]

REQUIRED_TEXT = {
    "README.md": [
        "Asian Institute of Management",
        "Capstone",
        "MIT",
        "LongCat",
        "DeepSeek",
        "LangSmith",
        "English-only",
        "Alibaba",
        "HANDOVER.md",
        "Repository scaffold",
    ],
    "AGENTS.md": [
        "SWAS",
        "alibaba-swas",
        "LongCat",
        "DeepSeek",
        "LangSmith",
        "English-only",
        "Do not do",
        "2 GB",
        "Scaffold status",
    ],
    "HANDOVER.md": [
        "Maintenance rule",
        "What is next",
        "Do not do",
        "alibaba-swas",
        "Scaffold",
    ],
    "docs/runbook.md": ["alibaba-swas", "SWAS", "Ubuntu 26.04", "Docker"],
    "docs/decisions.md": ["Decision Log"],
    "LICENSE": ["MIT License"],
    "pyproject.toml": [
        'name = "bidabida"',
        'requires-python = ">=3.12"',
        "MIT",
        "langsmith",
        "fastembed",
        "lancedb",
    ],
    "docker-compose.yml": [
        "app:",
        "proxy:",
        "read_only: true",
        "no-new-privileges:true",
        "./data:/app/data",
    ],
    "deploy/proxy/docker-compose.yml": ["caddy:", "80:80", "443:443", "name: proxy"],
    "deploy/proxy/Caddyfile": ["bidabida-app:8000", "reverse_proxy"],
    "DEPLOYMENT.md": ["shared", "proxy", "BidaBida", "do not"],
    "deploy/proxy/Caddyfile": ["bidabida-app:8000", "reverse_proxy"],
    ".env.example": [
        "LONGCAT_API_KEY",
        "DEEPSEEK_API_KEY",
        "LANGSMITH_API_KEY",
        "SECRET_KEY",
        "CORS_ORIGINS",
    ],
    "app/main.py": ["create_app", "health"],
    "app/api/routes/health.py": ["/health", "status"],
    "app/agent/router.py": ["ModelRouter", "fallback"],
    "app/models/longcat.py": ["LongCatProvider"],
    "app/models/deepseek.py": ["DeepSeekProvider"],
    "app/rag/embeddings.py": ["bge-small-en-v1.5"],
    "app/telemetry.py": ["opentelemetry", "LangSmith"],
    "app/guardrails/rate_limit.py": ["RateLimiter"],
    "app/guardrails/injection.py": ["InjectionClassifier"],
    "app/guardrails/pii.py": ["redact"],
    "app/guardrails/output_validation.py": ["validate_report"],
    "app/guardrails/quotas.py": ["QuotaTracker"],
    "app/persistence/sqlite.py": ["SQLiteStore"],
    "scripts/deploy.sh": ["alibaba-swas"],
    "evals/rag_golden.csv": ["id,category,question"],
    "evals/scenarios.csv": ["id,scenario,input"],
    "evals/prompt_variants.yaml": ["variants:"],
    "evals/judge_prompt.md": ["judge"],
    ".github/workflows/ci.yml": [
        "lint",
        "format",
        "types",
        "unit",
        "integration",
        "e2e",
        "spec",
        "build",
    ],
    "requirements-core.txt": ["pytest-timeout"],
    "requirements.lock": ["fastapi"],
    "docs/branch-protection.md": ["required_status_checks", "lint", "spec"],
    "scripts/apply-branch-protection.sh": ["gh api", "protection"],
}

FORBIDDEN_IMPORTS = [
    "import fitz",
    "from fitz",
    "import redis",
    "from redis",
    "qdrant_client",
    "import ollama",
    "sentence_transformers",
    "import torch",
    "langchain",
    "llama_index",
]

FORBIDDEN_COMPOSE = [
    "phoenix",
    "qdrant",
    "ollama",
    "postgres",
    "valkey",
    "redis",
    "grafana",
    "loki",
    "signoz",
]

REQUIRED_TOOLS = [
    "check_eligibility",
    "check_deadline",
    "check_documents",
    "check_budget_capacity",
    "check_tender_compliance",
    "lookup_rules",
]

REQUIRED_MODELS = ["LongCatProvider", "DeepSeekProvider", "ModelRouter"]

REQUIRED_OBS = ["langsmith", "opentelemetry", "LangSmith"]

REQUIRED_DEPLOY = ["alibaba-swas", "SWAS", "ssh"]

REQUIRED_EVALS = [
    "evals/rag_golden.csv",
    "evals/scenarios.csv",
    "evals/prompt_variants.yaml",
    "evals/judge_prompt.md",
]

REQUIRED_TEST_DIRS = ["tests/unit", "tests/integration", "tests/e2e"]


@dataclass
class Check:
    name: str
    ok: bool
    detail: str
    required: bool = True


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8", errors="replace")


def check_files() -> list[Check]:
    checks = []
    for path in REQUIRED_FILES:
        checks.append(
            Check(
                f"file:{path}",
                (ROOT / path).exists(),
                "missing" if not (ROOT / path).exists() else "present",
            )
        )
    return checks


def check_text() -> list[Check]:
    checks = []
    for path, needles in REQUIRED_TEXT.items():
        try:
            content = read(path).lower()
        except FileNotFoundError:
            checks.append(Check(f"text:{path}", False, "file missing"))
            continue
        missing = [n for n in needles if n.lower() not in content]
        checks.append(
            Check(
                f"text:{path}", not missing, "missing: " + ", ".join(missing) if missing else "ok"
            )
        )
    return checks


def check_forbidden_imports() -> list[Check]:
    checks = []
    for path in sorted((ROOT / "app").rglob("*.py")):
        content = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        for needle in FORBIDDEN_IMPORTS:
            if needle in content:
                checks.append(Check(f"forbidden-import:{rel}", False, needle))
    if not checks:
        checks.append(Check("forbidden-imports", True, "none found"))
    return checks


def check_compose() -> list[Check]:
    content = read("docker-compose.yml").lower()
    checks = []
    for needle in FORBIDDEN_COMPOSE:
        checks.append(
            Check(
                f"compose-forbidden:{needle}",
                needle not in content,
                "found" if needle in content else "absent",
            )
        )
    for needle in ["app:", "proxy:", "read_only: true", "no-new-privileges:true", "./data:/app/data"]:
        checks.append(
            Check(
                f"compose-required:{needle}",
                needle in content,
                "present" if needle in content else "missing",
            )
        )
    proxy = read("deploy/proxy/docker-compose.yml").lower()
    for needle in ["caddy:", "80:80", "443:443"]:
        checks.append(
            Check(
                f"proxy-required:{needle}",
                needle in proxy,
                "present" if needle in proxy else "missing",
            )
        )
    return checks


def check_tools() -> list[Check]:
    content = "\n".join(
        p.read_text(encoding="utf-8", errors="replace") for p in (ROOT / "app/tools").glob("*.py")
    )
    return [
        Check(f"tool:{name}", name in content, "present" if name in content else "missing")
        for name in REQUIRED_TOOLS
    ]


def check_models() -> list[Check]:
    content = "\n".join(
        p.read_text(encoding="utf-8", errors="replace") for p in (ROOT / "app").rglob("*.py")
    )
    return [
        Check(f"model:{name}", name in content, "present" if name in content else "missing")
        for name in REQUIRED_MODELS
    ]


def check_obs() -> list[Check]:
    pyproject = read("pyproject.toml").lower()
    telemetry = read("app/telemetry.py").lower()
    return [
        Check(
            "obs:langsmith",
            "langsmith" in pyproject,
            "present" if "langsmith" in pyproject else "missing",
        ),
        Check(
            "obs:opentelemetry",
            "opentelemetry" in telemetry,
            "present" if "opentelemetry" in telemetry else "missing",
        ),
        Check(
            "obs:langsmith-telemetry",
            "langsmith" in telemetry,
            "present" if "langsmith" in telemetry else "missing",
        ),
    ]


def check_deploy() -> list[Check]:
    runbook = read("docs/runbook.md").lower()
    agents = read("AGENTS.md").lower()
    deploy = read("scripts/deploy.sh").lower()
    return [
        Check(
            "deploy:ssh-alias",
            "alibaba-swas" in runbook,
            "present" if "alibaba-swas" in runbook else "missing",
        ),
        Check("deploy:swas", "swas" in agents, "present" if "swas" in agents else "missing"),
        Check("deploy:ssh-script", "ssh" in deploy, "present" if "ssh" in deploy else "missing"),
    ]


def check_evals() -> list[Check]:
    checks = []
    for path in REQUIRED_EVALS:
        checks.append(
            Check(
                f"eval:{path}",
                (ROOT / path).exists(),
                "present" if (ROOT / path).exists() else "missing",
            )
        )
    variants = read("evals/prompt_variants.yaml")
    checks.append(
        Check(
            "eval:variants",
            all(f"id: {v}" in variants for v in "ABC"),
            "A/B/C present" if all(f"id: {v}" in variants for v in "ABC") else "missing variant",
        )
    )
    return checks


def check_tests() -> list[Check]:
    checks = []
    for path in REQUIRED_TEST_DIRS:
        checks.append(
            Check(
                f"tests:{path}",
                (ROOT / path).is_dir(),
                "present" if (ROOT / path).is_dir() else "missing",
            )
        )
    return checks


def pending_checks(strict: bool) -> list[Check]:
    checks = []
    rag = ROOT / "evals/rag_golden.csv"
    scenarios = ROOT / "evals/scenarios.csv"
    rag_rows = max(
        0, sum(1 for _ in csv.DictReader(rag.open(encoding="utf-8"))) if rag.exists() else 0
    )
    scenario_rows = max(
        0,
        sum(1 for _ in csv.DictReader(scenarios.open(encoding="utf-8")))
        if scenarios.exists()
        else 0,
    )
    checks.append(Check("pending:rag-24", rag_rows == 24, f"{rag_rows}/24 rows", required=strict))
    checks.append(
        Check(
            "pending:scenarios-20", scenario_rows >= 20, f"{scenario_rows}/20 rows", required=strict
        )
    )
    stubs = [
        p
        for p in (ROOT / "app/tools").glob("*.py")
        if "NotImplementedError" in p.read_text(encoding="utf-8", errors="replace")
    ]
    checks.append(
        Check("pending:tools-implemented", not stubs, f"{len(stubs)} tool stubs", required=strict)
    )
    results = [
        p for p in (ROOT / "evals/results").glob("*") if p.suffix in {".csv", ".json", ".md"}
    ]
    checks.append(
        Check(
            "pending:eval-results", bool(results), f"{len(results)} result files", required=strict
        )
    )
    demo = list((ROOT / "docs").rglob("*.mp4")) + list((ROOT / "docs").rglob("*.mov"))
    checks.append(
        Check("pending:demo-video", bool(demo), f"{len(demo)} video files", required=strict)
    )
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="fail on pending items")
    args = parser.parse_args()

    checks: list[Check] = []
    checks += check_files()
    checks += check_text()
    checks += check_forbidden_imports()
    checks += check_compose()
    checks += check_tools()
    checks += check_models()
    checks += check_obs()
    checks += check_deploy()
    checks += check_evals()
    checks += check_tests()
    checks += pending_checks(args.strict)

    failures = [c for c in checks if c.required and not c.ok]
    pending = [c for c in checks if not c.required and not c.ok]

    for check in checks:
        if check.ok:
            status = "PASS"
        elif check.required:
            status = "FAIL"
        else:
            status = "PENDING"
        print(f"{status:8} {check.name}: {check.detail}")

    print()
    print(
        f"required: {len([c for c in checks if c.required])}  failures: {len(failures)}  pending: {len(pending)}"
    )
    if failures:
        print("Spec verification FAILED.")
        return 1
    if pending:
        print("Spec verification passed with pending items. Run --strict before submission.")
    else:
        print("Spec verification passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
