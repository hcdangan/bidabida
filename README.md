<p align="center">
  <img src="assets/aim_logo.png" alt="Asian Institute of Management" width="240">
</p>

# BidaBida

**Government Bid-Readiness and Tender-Compliance Copilot for Philippine MSMEs**

> A capstone project submitted to the **Asian Institute of Management** in partial fulfillment of the requirements for the **Post-Graduate Certificate in Generative AI and Agentic AI**, Pillar 5 (Weeks 23–24).

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.12-blue.svg" alt="Python 3.12">
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/host-Alibaba%20ECS%202GB-orange.svg" alt="Host: Alibaba ECS 2GB">
  <img src="https://img.shields.io/badge/status-design%20baseline%20v2.0-blueviolet.svg" alt="Status: design baseline v2.0">
</p>

---

## Status

**Design baseline v2.0 + implemented workflow (six tools, RAG, LangGraph planner, guardrails, report builder) + 24-question golden dataset and an offline retrieval baseline. Server prepared; BidaBida scaffold deployed at https://bida.47.236.85.46.nip.io. Live-model evals, LangSmith exports, and the demo video are still pending.**

The repository contains the capstone documentation, the architecture figure, the build guide, the deployment runbook, and a runnable scaffold (FastAPI + Docker Compose + shared Caddy proxy + tests + eval templates). The app starts and `/health` returns 200; the shared Caddy proxy routes to it; `POST /api/analyze` runs the guarded LangGraph workflow (guard -> extract -> retrieve -> six checks -> synthesize -> validate). The 24-question RAG golden dataset, the 20 scenarios, and an offline retrieval baseline (`hit@5` 0.917, MRR 0.889) are in `evals/`.

## The problem

Government procurement is a recurring source of revenue for Philippine micro, small, and medium enterprises (MSMEs), but the bidding document is where a supplier can lose before evaluation. A single missed PCAB level, a missing tax clearance, a deadline counted in the wrong kind of day, or a performance security the supplier cannot front can disqualify an otherwise capable bidder. The tender itself can also be defective — an advertisement period below the IRR minimum, undisclosed evaluation criteria, or an incomplete BAC composition — and the supplier may never know it could have asked.

A general-purpose chat model can summarise a bidding document. It cannot reliably run a requirement-by-requirement eligibility matrix, compute a business-day deadline around Philippine holidays, compare the ABC and securities with a supplier's line of credit, or audit the tender against the IRR with a citation for every claim.

## The solution

BidaBida reads a bidding document, Terms of Reference, or PhilGEPS posting; extracts the eligibility, documentary, deadline, and budget requirements; checks them against Republic Act No. 9184 and its IRR, the relevant GPPB and PhilGEPS issuances, and the supplier's own profile; and returns a cited bid-readiness report in English.

The report states:

- the overall verdict — eligible, conditional, not eligible, or needs more information;
- an item-by-item eligibility matrix with the exact document clause for each result;
- a document checklist with missing, expiring, and ready items;
- the deadline in calendar days and business days, with the holiday list;
- the capacity check for the ABC, bid security, and performance security;
- tender-compliance red flags and the questions to ask the BAC;
- the extracted facts used, so the supplier can correct an OCR error;
- next steps and the official escalation routes.

BidaBida never bids, pays, submits, or contacts the BAC on the supplier's behalf.

## The six checks

| # | Check | Question answered | Rule / data anchor |
|---|---|---|---|
| 1 | `check_eligibility` | Does the supplier meet each stated requirement? | TOR; RA 9184/IRR eligibility rules |
| 2 | `check_deadline` | When is it due in business days? Is the ad period long enough? | IRR advertisement period; PH holiday proclamation |
| 3 | `check_documents` | Which required documents are missing or expiring? | TOR documentary requirements |
| 4 | `check_budget_capacity` | Can the supplier handle the ABC, bid security, and performance security? | TOR; IRR security rules |
| 5 | `check_tender_compliance` | Does the tender itself comply with the IRR? | RA 9184/IRR; GPPB issuances |
| 6 | `lookup_rules` | What exactly does the rule say, with citation? | RA 9184, IRR, GPPB/PhilGEPS corpus |

Each check returns **pass / flag / needs-info / unverifiable**, a short reason, the evidence, and a citation with the document and section.

## Agentic capabilities

- **Tool / function calling** — six typed tools with schemas, timeouts, and defined failure modes.
- **RAG with citations** — hybrid BM25 + embedding retrieval over a dated rule corpus; every flag is tied to a retrieved passage.
- **Multi-step planning** — extract → confirm → select checks → run → synthesise → validate → respond.
- **Session memory** — supplier profile and corrections with a TTL and an explicit reset; no durable PII.
- **Multimodal intake** — text, PDF, and screenshot extraction with confidence and source snippets.
- **Clarification, refusal, escalation** — ask for missing fields, refuse unsafe or out-of-scope requests, and escalate legal or protest questions.
- **Model fallback** — LongCat is primary; DeepSeek takes over on timeout, rate limit, invalid JSON, empty output, token exhaustion, or budget exhaustion.

## Architecture

![BidaBida end-to-end architecture](docs/architecture/bidabida_architecture.png)

The request enters through Caddy, is planned by a small state machine, and is processed by a model router that tries LongCat first and DeepSeek on failure. The deterministic tool layer performs the checks. Retrieval supplies rule citations. `fastembed` and LanceDB/NumPy provide embeddings and vector search. SQLite and diskcache provide persistence and caching. OpenTelemetry sends traces and eval results to LangSmith.

## Model layer

| Provider | Role | Why |
|---|---|---|
| **LongCat** | Primary | Already subscribed; OpenAI-compatible; fast and cheap |
| **DeepSeek** | Fallback | Already subscribed; takes over on failure or token exhaustion |

The router retries the primary once, then falls back on timeout, HTTP 429/5xx, invalid JSON, empty output, context/token limit, budget exhaustion, or content filter. If both fail, the app returns a graceful error or a document-only report. Every call records `model.provider`, `model.name`, `fallback.used`, `fallback.reason`, tokens, cost, and latency.

## Observability and evaluation

- **LangSmith** is the primary telemetry and eval platform. It is hosted, so it uses zero server RAM; the free tier is capped and retention may be short, so results are exported to the repository.
- **OpenTelemetry** is the common instrumentation layer. The app can switch to **Arize Phoenix** by changing the exporter endpoint; Phoenix is optional and should run on a laptop or eval-only, not required on the 2 GB server; LangSmith remains primary.
- **Golden dataset:** 24 RAG questions, 20 agent scenarios, 3 prompt variants, baseline, before/after improvement, failure case, fallback scenarios, and abuse/injection scenarios.
- **Evals:** Ragas, DeepEval, TruLens, and Promptfoo, run on demand and exported to `evals/results/`.
- **Proof:** LangSmith screenshots, exported JSON/CSV, repository tables, and the demo video.

## Deployment

- **Host:** Alibaba Cloud SWAS, 2 vCPU / 2 GB / 40 GB ESSD, Singapore, ~$8/month.
- **Shared proxy:** one Caddy container (`deploy/proxy/`) publishes 80/443 and routes by hostname; BidaBida is one Compose project on the shared `proxy` network.
- **BidaBida container:** `app` only (FastAPI + Gradio/simple UI); no published ports; `backend` internal network.
- **Other projects:** separate Compose projects on the same `proxy` network; see [`DEPLOYMENT.md`](DEPLOYMENT.md).
- **No local LLM or Qdrant. Phoenix is optional on the 2 GB server; LangSmith remains primary. No separate worker/embedder, Valkey, Postgres, or Uptime Kuma.**
- **English-only** output; no Filipino summary in the MVP.
- **TLS:** Caddy + Let's Encrypt for each hostname.
- **Backups:** per-project data directories; Alibaba OSS or local volume snapshots via rclone/restic.
- **Uptime:** external free monitor or a cron healthcheck.

## Repository scaffold

```bash
cp .env.example .env
make install
make dev
# open http://127.0.0.1:8000/docs
```

Or with Docker:

```bash
docker compose up -d --build
```

The scaffold includes a FastAPI app factory, config, logging, telemetry, API routes, agent, model providers, six deterministic tools, the RAG pipeline, the LangGraph planner, the model router with a DeepSeek fallback, the report builder, input/output guardrails, an optional Gradio UI, tests, and the golden dataset with an offline retrieval evaluation.

## CI gates

GitHub Actions runs on every push and pull request:

| Gate | What it checks |
|---|---|
| `lint` | Ruff lint rules |
| `format` | Ruff formatting |
| `types` | Mypy type checking |
| `unit` | Fast unit tests (30s timeout) |
| `integration` | API and SQLite tests (60s timeout) |
| `e2e` | Live server health/index/API checks (120s timeout) |
| `spec` | Plan/contract verifier (`scripts/verify_spec.py`) |
| `lock` | Reproducible `requirements.lock` |
| `secrets` | Secret/private-key scan |
| `build` | Docker build, `/health`, non-root user, SBOM/Trivy |

`spec-strict` and `security` are non-blocking until the golden dataset, tool implementations, eval results, and demo video are complete. Branch protection is documented in [`docs/branch-protection.md`](docs/branch-protection.md) and applied with `scripts/apply-branch-protection.sh`.

## Repository structure

```
bidabida/
├─ app/
│  ├─ api/                 # routes, deps
│  ├─ agent/               # planner, memory, router, fallback
│  ├─ models/              # LongCat/DeepSeek providers
│  ├─ tools/               # six deterministic tools
│  ├─ rag/                 # embeddings, store, retriever, ingest
│  ├─ prompts/             # extraction, synthesis, guardrail, variants
│  ├─ schemas/             # document, profile, checks, report
│  ├─ report/              # report builder
│  ├─ guardrails/          # input, injection, PII, output, rate limit, quotas
│  ├─ ui/                  # optional Gradio UI
│  ├─ templates/           # index.html
│  └─ main.py              # FastAPI app factory
├─ data/                   # snapshots, rules, fixtures (templates)
├─ evals/                  # golden dataset templates, judge prompt, eval entrypoints
├─ tests/                  # unit, integration, e2e tests
├─ docs/                   # runbook, decisions, branch protection, architecture, preview
├─ scripts/                # dev, test, lint, deploy, spec, secrets, branch protection
├─ .github/workflows/ci.yml
├─ Dockerfile
├─ docker-compose.yml
├─ deploy/proxy/          # shared Caddy proxy
├─ pyproject.toml
├─ requirements.txt
├─ requirements-dev.txt
├─ requirements-core.txt
├─ requirements.lock
├─ .env.example
├─ Makefile
├─ DEPLOYMENT.md
├─ AGENTS.md
├─ HANDOVER.md
├─ README.md
└─ LICENSE
```

## Documentation

- **[BidaBida Capstone Project Documentation v2.0 (Word)](BidaBida_Capstone_Project_Documentation_v2.0.docx)** — the full capstone documentation: problem, scope, architecture, tools, data, prompts, evaluation, responsible AI, deployment, rubric alignment, timeline, risks, and references.
- **[PDF preview](docs/preview/BidaBida_Capstone_Project_Documentation_v2.0.pdf)** — a rendered copy of the same document.
- **[Architecture figure](docs/architecture/bidabida_architecture.png)** — the end-to-end diagram used in the documentation.
- **[AGENTS.md](AGENTS.md)** — the build guide: final architecture, 2 GB constraints, model router, LangSmith, golden dataset, and coding rules.
- **[DEPLOYMENT.md](DEPLOYMENT.md)** — shared-host deployment guide for other projects.
- **[HANDOVER.md](HANDOVER.md)** — current state, next actions, open questions, and session log for a new agent or session.

## Responsible AI

- **Decision support only.** BidaBida advises; the supplier decides.
- **No guarantee.** The report states findings and uncertainty; it never says a bid or a tender is "safe" or "legal."
- **Cite or stay silent.** Every claim is tied to a retrieved passage; if the corpus has no passage, the report says so.
- **Minimise data.** Only business data is collected; no personal data; session-only memory; no durable document store.
- **Fail honestly.** Missing information, unreadable documents, provider failures, and tool failures are reported, not hidden.
- **Human oversight.** The supplier confirms the extracted facts and the profile before the checks run.
- **Token abuse and injection protection.** Anonymous sessions, rate limits, quotas, budget guards, a prompt-injection classifier, two-model isolation, and output validation.

## License and proprietary exceptions

This project is licensed under the **MIT License** — see [LICENSE](LICENSE).

The MIT License covers the original code and documentation. It does **not** cover third-party content, including public bidding documents, legal texts, or the Asian Institute of Management logo. The AIM logo is a trademark of the Asian Institute of Management and is used here for identification of the capstone submission only; it is not licensed under the MIT License.

The application stack is open-source, with explicit proprietary exceptions:

- **LongCat API** — primary model provider (existing subscription).
- **DeepSeek API** — fallback model provider (existing subscription).
- **LangSmith** — hosted telemetry and eval platform (free tier; proprietary).
- **Alibaba Cloud** — hosting (ECS General-purpose).

These exceptions are documented in `AGENTS.md` and the project documentation.

## Acknowledgments

- **Asian Institute of Management** — Post-Graduate Certificate in Generative AI and Agentic AI, Capstone (Pillar 5, Weeks 23–24).
- **Government Procurement Policy Board (GPPB)** and the **Philippine Government Electronic Procurement System (PhilGEPS)** — public procurement rules and postings used as reference material.
- **Official Gazette of the Republic of the Philippines** — Republic Act No. 9184 and its Implementing Rules and Regulations.

## Disclaimer

BidaBida is a capstone project and a decision-support prototype. It is not legal advice, it is not an official tool of the Asian Institute of Management, the GPPB, or PhilGEPS, and it does not guarantee eligibility or compliance. Verify the requirements with the BAC and PhilGEPS before you bid.
