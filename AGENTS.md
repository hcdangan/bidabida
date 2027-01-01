# AGENTS.md — BidaBida Build Guide

> **Read this before writing any code.** This is the operating manual for the BidaBida capstone build. It fixes the final architecture, the 2 GB Alibaba deployment, the LongCat primary / DeepSeek fallback model layer, the LangSmith telemetry and eval stack, and the rules that keep the project reproducible and compliant.

## 0. Project snapshot

- **Project:** BidaBida — government bid-readiness and tender-compliance copilot for Philippine MSMEs.
- **Capstone:** Asian Institute of Management, Post-Graduate Certificate in Generative AI and Agentic AI, Pillar 5 (Weeks 23–24).
- **Repository:** https://github.com/hcdangan/bidabida (public, MIT).
- **Documentation:** `BidaBida_Capstone_Project_Documentation_v2.0.docx`, `docs/preview/BidaBida_Capstone_Project_Documentation_v2.0.pdf`.
- **Status:** design baseline v2.0; build in progress.
- **License:** MIT (see `LICENSE`). The AIM logo and third-party content are excluded.
- **Language:** English-only. No Filipino summary in the MVP.
- **Host:** Alibaba Cloud ECS General-purpose, 2 vCPU / 2 GiB / 40 GiB, Singapore, ~$8/month (verify current price).
- **Models:** LongCat API primary; DeepSeek API fallback. Both subscriptions are already held.
- **Observability/evals:** LangSmith (hosted) primary; Arize Phoenix optional on a laptop or eval-only.

## 1. Final architecture at a glance

```
User → Caddy (TLS) → app (FastAPI + Gradio/simple UI)
                       ├─ Model router → LongCat (primary) → DeepSeek (fallback)
                       ├─ fastembed + bge-small-en-v1.5
                       ├─ LanceDB/NumPy + SQLite
                       ├─ Tesseract/RapidOCR (on demand)
                       ├─ diskcache
                       └─ OTel → LangSmith (traces/evals)

Golden dataset/evals → LangSmith + evals/results/
```

- All components run in Docker containers; the host runs Docker and OS-level security.
- No local LLM, no Qdrant, no separate worker/embedder, no Valkey/Postgres/Uptime Kuma. Phoenix is optional on the 2 GB server.
- English-only; no Filipino summary.

### 1.1 Scaffold status

The repository is scaffolded: FastAPI app factory, config, logging, telemetry, API routes, agent, models, tools, RAG, prompts, schemas, report, guardrails, optional Gradio UI, Docker Compose (app only; shared Caddy proxy in deploy/proxy/), tests, and eval templates. The app starts and `/health` returns 200. The six tools, the RAG pipeline, the LangGraph planner, the model router, the report builder, and the guardrails are implemented, and `POST /api/analyze` runs the workflow end to end. The 24-question RAG golden dataset, the 20 scenarios, and an offline retrieval baseline exist in `evals/` (baseline `hit@5` 0.917, MRR 0.889). The server is prepared: Docker installed, shared Caddy proxy running, BidaBida scaffold deployed at https://bida.47.236.85.46.nip.io. Next: run the live-model evals (Ragas/DeepEval/Promptfoo) against LangSmith, export the results, then record the demo video.

### 1.2 CI gates

GitHub Actions runs `lint`, `format`, `types`, `unit`, `integration`, `e2e`, `spec`, `lock`, `secrets`, and `build` on every push and pull request. The `spec` gate runs `scripts/verify_spec.py` and checks the plan/contract, not just tests. `spec-strict` and `security` are non-blocking until the project is complete. Branch protection is documented in `docs/branch-protection.md`; apply it with `scripts/apply-branch-protection.sh`.

## 2. Non-negotiable constraints

1. **Open-source application components.** The explicit proprietary exceptions are: LongCat API, DeepSeek API, LangSmith, and Alibaba Cloud hosting. Document them in the README and the documentation.
2. **No secrets in Git.** `.env`, API keys, model weights, and private keys are never committed.
3. **No PII.** No personal names, phone numbers, emails, account numbers, or faces in code, logs, traces, tests, or the demo.
4. **No invented results.** Evaluation numbers are recorded only after a run. Targets are labelled as targets.
5. **Advisory only.** The app never bids, pays, submits, or contacts the BAC.
6. **Do not modify `requirements/`.** It contains copyrighted AIM documents.
7. **Do not deploy without approval.** The server is shared infrastructure; deploy only after the user confirms the domain, DNS, and server size.
8. **Keep the MVP narrow.** Six checks, one document family, English-only, 2 GB.
9. **Avoid spending.** The only hosting cost is Alibaba ECS ~$8/month. LongCat and DeepSeek are existing subscriptions. LangSmith free tier is $0. No other costs.

## 3. Hosting: Alibaba Cloud SWAS (Simple Application Server)

| Item | Value |
|---|---|
| Shape | 2 vCPU, 2 GiB RAM, 40 GiB ESSD |
| Bandwidth | 200 Mbit/s |
| OS | Ubuntu 26.04 LTS (Docker-compatible) |
| Region | Singapore (verify availability) |
| Cost | ~$8/month (verify current price) |
| Runtime | Docker Engine + Compose v2 |
| Reverse proxy | Shared Caddy in `deploy/proxy/` + Let's Encrypt |
| Shared network | `proxy` (external); each project attaches with a unique alias |
| Firewall | UFW + Alibaba security group: 22 (your IP), 80, 443 |
| Swap | 1–2 GB; `vm.swappiness=10` |
| Disk | 40 GiB; avoid PyTorch; use ONNX; log rotation |
| Backups | Alibaba OSS or local volume snapshots via rclone/restic; test restore |
| Uptime | External free monitor (UptimeRobot/Better Stack) or a cron healthcheck |
| CI | GitHub Actions free for the public repo; or manual deploy |
| Access | SSH alias `alibaba-swas`; user `root`; port 22; key `~/.ssh/alibaba_swas` |
| Domain | A domain you own, or a free DDNS/nip.io hostname; Caddy obtains Let's Encrypt |

**Do not use Oracle Cloud, Vercel, or Supabase.** The user has ruled them out.

**Deployment access:** The server is an Alibaba Cloud Simple Application Server (SWAS), not an ECS instance. The Workbench CLI does **not** support SWAS. Use standard SSH with the `alibaba-swas` alias. The private key is `~/.ssh/alibaba_swas`; never commit it. See `docs/runbook.md` for the BidaBida procedure and `DEPLOYMENT.md` for deploying other projects on the shared proxy.

## 4. Docker topology (2 GB)

```yaml
services:
  app:
    build: .
    env_file: .env
    networks:
      proxy:
        aliases: [bidabida-app]
      backend:
    mem_limit: 1g
    cpus: 1.5
    restart: unless-stopped
    read_only: true
    tmpfs: ["/tmp:size=64m,mode=1777"]
    volumes: ["./data:/app/data"]
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
      interval: 30s
      timeout: 5s
      retries: 3

networks:
  proxy:
    external: true
  backend:
    internal: true
```

- **No local LLM, Qdrant, separate worker/embedder, Valkey, or Postgres on the 2 GB server. Phoenix is optional on the 2 GB server, but LangSmith remains primary.**
- The app is **one process** (FastAPI + Gradio/simple UI); `uvicorn --workers 1`.
- OCR and extraction run **on demand**, with concurrency 1.
- Optional `phoenix` profile for eval-only or a laptop; optional on the 2 GB server.

## 5. Model layer: LongCat primary, DeepSeek fallback

Both providers are OpenAI-compatible. Use `httpx` or the `openai` client with a configurable base URL.

**Environment variables:**

```bash
LONGCAT_API_KEY=...
LONGCAT_BASE_URL=...
LONGCAT_MODEL=...
DEEPSEEK_API_KEY=...
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=...
```

**`ModelRouter` policy:**

1. Try the primary provider (LongCat).
2. Retry once on transient errors with backoff.
3. Fall back to DeepSeek on: timeout, HTTP 429, HTTP 5xx, invalid JSON, empty output, context/token limit, budget exhaustion, or content filter.
4. If both fail: return a graceful error or a document-only report.
5. Log `model.provider`, `model.name`, `fallback.used`, `fallback.reason`, tokens, cost, and latency.

**Token exhaustion:** track per-provider usage. When the primary quota or context is exhausted, switch to DeepSeek for the rest of the request or session. Do not double-bill; do not call both providers for the same step.

**Prompt compatibility:** use the same prompt and JSON schema for both. Handle context-length differences by chunking the document. DeepSeek may be stronger at reasoning; LongCat may be faster/cheaper. Choose the primary on measured quality and cost.

**Security:** keys live in `.env`, never in logs, traces, or the client. Apply rate limits and PII redaction before any provider call.

**Evaluation:** add fallback scenarios S26–S28 (primary timeout, invalid JSON, token limit). Measure fallback success rate, output quality, latency, and cost.

## 6. Application stack

| Layer | Choice | Notes |
|---|---|---|
| Language | Python 3.12 | Slim image |
| API | FastAPI + Uvicorn | One worker |
| Validation | Pydantic + pydantic-settings | Typed boundaries |
| UI | Gradio mounted on FastAPI, or simple HTML/Alpine.js | Avoid a separate Chainlit process; keep the app to one process |
| Embeddings | `fastembed` + `BAAI/bge-small-en-v1.5` | English-only, ~133 MB, ONNX |
| Vector search | LanceDB embedded or NumPy cosine + BM25 | No Qdrant |
| Reranker | Small cross-encoder or skip | Skip if RAM is tight; 2 GB gives headroom |
| PDF | pypdf, pypdfium2, pdfplumber | No PyMuPDF |
| OCR | Tesseract `eng` or RapidOCR (ONNX) | On demand |
| Cache | diskcache/SQLite | No Valkey |
| Database | SQLite | No Postgres |
| Auth | No accounts for the MVP; anonymous signed session + rate limits | Optional `fastapi-users` later |
| Telemetry | OpenTelemetry SDK + `langsmith` SDK/OTel | LangSmith primary |
| Logging | structlog JSON | No PII |

## 7. Observability and evals: LangSmith primary

- **LangSmith** is hosted: zero server RAM, but the free tier is capped and retention may be short. Export evidence to the repo.
- **OpenTelemetry** is the common instrumentation layer. The app can switch to Arize Phoenix by changing the exporter endpoint.
- **Spans:** `extract_document`, `check_eligibility`, `check_deadline`, `check_documents`, `check_budget_capacity`, `check_tender_compliance`, `lookup_rules`, `synthesize_report`, `guardrail_check`, `longcat_chat`, `deepseek_chat`.
- **Attributes:** `model.provider`, `model.name`, `prompt.variant`, `tool.name`, `retrieval.hits`, `citation.ids`, `tokens.in`, `tokens.out`, `cost`, `latency_ms`, `status`, `fallback.used`, `fallback.reason`.
- **Golden dataset:** 24 RAG questions, 20 scenarios, 3 prompt variants, baseline, before/after, failure case, fallback scenarios, abuse/injection scenarios.
- **Store:** `evals/` as CSV/JSON/YAML. Import into LangSmith, run evals, export to `evals/results/`.
- **Proof:** LangSmith screenshots, exported JSON/CSV, repo tables, and the demo video.
- **Optional Phoenix:** run on a laptop, a separate small instance, or eval-only; optional on the 2 GB server. LangSmith remains primary.
- **Logs:** Docker `json-file` with `max-size`/`max-file`; no PII.
- **Uptime:** external free monitor or a cron healthcheck.

## 8. Golden dataset

| File | Contents |
|---|---|
| `evals/rag_golden.csv` | 24 questions, reference answers, gold citations, expected behavior |
| `evals/scenarios.csv` | 20 scenarios, inputs, expected behavior, tools, metric |
| `evals/prompt_variants.yaml` | A/B/C prompts and test inputs |
| `evals/baseline_results.csv` | Baseline vs BidaBida results |
| `evals/after_results.csv` | Targeted improvement before/after |
| `evals/failure_case.md` | Trace, root cause, fix, after, limitation |
| `evals/results/` | LangSmith exports, screenshots, tables |

- **English-only.** Replace the Filipino scenario with an English edge case (for example, a joint venture or a late bid).
- Add fallback scenarios S26–S28 and abuse/injection scenarios S21–S25, T1–T6.
- Import the dataset into LangSmith; export results to the repo.

## 9. Prompt variants (English-only)

- **A — structured JSON-first, strict citation.** The default candidate.
- **B — conversational, plain-language.** Readable, but less strict.
- **C — concise audit-first.** Short verdict + matrix + citations, no narrative.

Compare all three on the same 20 scenarios; select the default on measured accuracy, citation faithfulness, safety, and latency.

## 10. Token abuse and injection protection

| Layer | Control |
|---|---|
| Identity | Anonymous signed session; optional account later |
| Rate limits | `slowapi` + `limits`; 429 with `Retry-After` |
| Quotas | Per-request, daily, monthly token caps |
| Input limits | 10 MB, 50 pages, 20k tokens per request |
| Concurrency | One model call at a time; timeout 120s |
| Caching | Document hash → extraction; query → retrieval |
| Budget guard | Estimate tokens before the model call |
| Injection | Treat the document as data; classifier; two-model isolation |
| Tool allowlist | The planner selects tools; the model cannot call arbitrary functions |
| Output validation | Citations, disclaimer, canary, PII, unsafe advice |
| API keys | Hashed, scoped, revocable; never logged |
| Sessions | HttpOnly/Secure/SameSite, CSRF, rotate, revoke |
| Logging | No document text, no PII; 30-day retention |

**Two-model isolation:** the extractor sees the document; the synthesizer sees only the validated JSON and retrieved passages. This limits the blast radius of prompt injection.

## 11. Security

- Caddy TLS; UFW; fail2ban; Alibaba security group.
- Non-root containers; read-only root; drop capabilities; `no-new-privileges`.
- Secrets in `.env`; no keys in images or Git.
- Trivy, gitleaks, pip-audit.
- Rate limits; PII redaction; no document storage.
- Prompt-injection defense; output validation.
- LongCat and DeepSeek keys stay server-side; never in the client or logs.

## 12. Build order (Week 23)

| Day | Work | Output |
|---|---|---|
| 1 | Scaffold; Docker; app + Caddy; LangSmith; LongCat/DeepSeek router | App responds; traces in LangSmith |
| 2 | Rule corpus; fastembed + LanceDB/NumPy; retrieval | Retrieval hits with citations |
| 3 | Six tools; unit tests | Typed tool results |
| 4 | Extraction with LongCat; JSON schema; fallback | Structured extraction; fallback works |
| 5 | Planner, memory, guardrails | End-to-end flow |
| 6 | UI; report rendering | Usable UI |
| 7 | OTel → LangSmith; trace review | Traces visible |
| 8 | Golden dataset: 24 questions, 20 scenarios | Eval datasets |
| 9 | Ragas/DeepEval/Promptfoo; baseline vs BidaBida | Results tables |
| 10 | Targeted improvement; failure case; fallback eval | Before/after evidence |
| 11 | Deploy to Alibaba 2 GB; Caddy; health | Public HTTPS URL |
| 12 | Backups; monitoring; abuse/injection tests | Operational stack |
| 13 | Documentation; demo video | Final evidence |
| 14 | Final review; submission | Complete repo |

## 13. Definition of done

- [ ] `docker compose up` starts the app and Caddy on the Alibaba 2 GB server.
- [ ] All six tools have unit tests and pass.
- [ ] RAG returns citations for every flag.
- [ ] The planner handles missing information and tool failure.
- [ ] LongCat is primary; DeepSeek fallback works on timeout, invalid JSON, and token limit.
- [ ] LangSmith shows traces and eval results; the golden dataset and exports are in the repo.
- [ ] Token abuse and prompt injection scenarios pass.
- [ ] The app is reachable over HTTPS.
- [ ] Backups and uptime checks are configured.
- [ ] README and documentation are updated.
- [ ] The demo video shows a guardrail firing, a fallback, and a graceful failure.
- [ ] CI gates green: lint, format, types, unit, integration, e2e, spec, lock, secrets, build.
- [ ] Branch protection applied from `docs/branch-protection.md`.
- [ ] Shared Caddy proxy running; BidaBida scaffold deployed at the public URL.

## 14. Coding conventions

- Python 3.12; type hints on public functions; Pydantic at the boundaries.
- One tool per file; small functions; no network calls inside a tool.
- Config via `pydantic-settings`; no hard-coded keys, model names, or thresholds.
- `structlog` JSON logs; no PII; no document text.
- OTel span per tool, retrieval, and model call; LangSmith export.
- `pytest` + `pytest-asyncio`; tests never call the network.
- `ruff` for lint/format; `mypy` for types; `pre-commit` hooks.
- Conventional commits; `main` branch; PRs for changes; no force push.
- Pin dependencies in `requirements.txt`.

## 15. Do not do

- Do not use Oracle Cloud, Vercel, or Supabase.
- Do not run a local LLM on the 2 GB server.
- Do not run Qdrant on the 2 GB server; Phoenix is optional.
- Do not use PyTorch or `sentence-transformers`; use `fastembed`/ONNX.
- Do not use PyMuPDF; use pypdf/pypdfium2/pdfplumber.
- Do not use Redis; use diskcache.
- Do not commit `.env`, API keys, or PII.
- Do not invent evaluation results.
- Do not modify `requirements/`.
- Do not deploy without the user's approval.
- Do not merge with a red CI gate or a failing spec verifier.
- Do not publish 80/443 from a project; only the shared Caddy proxy does.
- Do not modify `/opt/bidabiday` or its data; use a separate Compose project.
- Do not use the Workbench CLI for SWAS; use standard SSH.

## 16. Open questions

1. **Domain:** do you have one, or should we use a free DDNS/nip.io hostname?
2. **Alibaba region:** Singapore or another?
3. **LongCat:** exact model, context length, rate limits, and price?
4. **DeepSeek:** exact model name and context length?
5. **LangSmith:** free-tier caps and retention; do we need a paid plan?
6. **Golden dataset:** can a second reader review the 24 questions and 20 scenarios?
7. **Accounts:** confirm no accounts for the MVP.
8. **Backups:** Alibaba OSS or local snapshots?
9. **Uptime:** external free monitor or a cron healthcheck?
10. **CI:** GitHub Actions or manual deploy?

## 17. References

- Alibaba Cloud ECS General-purpose: https://www.alibabacloud.com/product/ecs (verify the current product page)
- LongCat: https://longcat.chat/ (verify the API docs)
- DeepSeek API: https://api-docs.deepseek.com/
- LangSmith: https://docs.smith.langchain.com/
- Arize Phoenix: https://docs.arize.com/phoenix
- OpenTelemetry: https://opentelemetry.io/
- fastembed: https://github.com/Qdrant/fastembed
- LanceDB: https://lancedb.github.io/lancedb/
- Tesseract: https://github.com/tesseract-ocr/tesseract
- RapidOCR: https://github.com/RapidAI/RapidOCR
- Ragas: https://docs.ragas.io/
- DeepEval: https://deepeval.confident-ai.com/
- TruLens: https://www.trulens.org/
- Promptfoo: https://promptfoo.dev/
- Caddy: https://caddyserver.com/docs
- Gradio: https://www.gradio.app/
- FastAPI: https://fastapi.tiangolo.com/
- SQLite: https://sqlite.org/
- diskcache: https://grantjenks.com/docs/diskcache/
- UptimeRobot: https://uptimerobot.com/
- rclone: https://rclone.org/
- restic: https://restic.net/
