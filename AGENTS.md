# AGENTS.md — BidaBida Build Guide

> **Read this before writing any code.** This is the operating manual for the BidaBida capstone build. It fixes the open-source stack, the Alibaba Cloud deployment target, the self-hosted eval and observability tooling, and the rules that keep the project reproducible and compliant.

## 0. Project snapshot

- **Project:** BidaBida — government bid-readiness and tender-compliance copilot for Philippine MSMEs.
- **Capstone:** Asian Institute of Management, Post-Graduate Certificate in Generative AI and Agentic AI, Pillar 5 (Weeks 23–24).
- **Repository:** https://github.com/hcdangan/bidabida (public, MIT).
- **Documentation:** `BidaBida_Project_Documentation_v1.0.docx`, `docs/preview/BidaBida_Project_Documentation.pdf`.
- **Current status:** design baseline complete; build and evaluation in progress.
- **License:** MIT (see `LICENSE`). The AIM logo and third-party content are excluded.

## 1. Non-negotiable constraints

1. **Open-source software only.** No proprietary SDKs, hosted APIs, or closed-source services in the application, eval, or observability stack. The cloud provider and domain registrar are the exception: they are the deployment platform, not application components.
2. **No secrets in Git.** `.env`, model weights, tokens, and private keys are never committed.
3. **No PII.** No personal names, phone numbers, emails, account numbers, or faces in code, logs, traces, tests, or the demo.
4. **No invented results.** Evaluation numbers are recorded only after a run. Targets are labelled as targets.
5. **Advisory only.** The app never bids, pays, submits, or contacts the BAC.
6. **Do not modify `requirements/`.** It contains copyrighted AIM documents.
7. **Do not deploy without approval.** The server is shared infrastructure; deploy only after the user confirms the domain, DNS, and server size.
8. **Keep the MVP narrow.** Six checks, one document family, one pilot agency, one language pair (English + Filipino summary).

## 2. Open-source stack

### 2.1 Application

| Layer | Component | License | Why |
|---|---|---|---|
| Language | Python 3.12 | PSF | Stable, well supported, easy to containerise. |
| API | FastAPI + Uvicorn | MIT / BSD-3 | Typed, async, small surface. |
| Validation | Pydantic + pydantic-settings | MIT | Schemas and environment config in one place. |
| UI | Chainlit | MIT | Chat + file upload + step display; easy to test. |
| Templating | Jinja2 | BSD-3 | Versioned prompt templates. |
| Structured output | Outlines or LM Format Enforcer | Apache 2.0 | Constrained JSON for extraction. |
| Rate limiting | SlowAPI | MIT | Per-IP and per-session limits. |
| Caching | diskcache (embedded) or Valkey | Apache 2.0 / BSD-3 | Avoid Redis (RSALv2/SSPL). |
| Config | Environment variables + pydantic-settings | — | No hard-coded values. |

### 2.2 LLM and model serving

| Option | Model | License | Serving | Notes |
|---|---|---|---|---|
| Primary (CPU) | Qwen2.5-7B-Instruct, Q4_K_M | Apache 2.0 | Ollama or llama.cpp | Best balance of quality and CPU speed; multilingual. |
| Primary (GPU) | Qwen2.5-14B/32B-Instruct | Apache 2.0 | vLLM | Use a separate GPU instance if latency matters. |
| Fallback (CPU) | Phi-4-mini-Instruct | MIT | Ollama/llama.cpp | Smaller, faster, weaker on long documents. |
| Multimodal (GPU) | Qwen2.5-VL-7B-Instruct | Apache 2.0 | vLLM/Ollama | Only if GPU; otherwise OCR + text LLM. |
| Embeddings | BAAI/bge-m3 | MIT | sentence-transformers/FlagEmbedding | Multilingual, good for English/Filipino. |
| Reranker | BAAI/bge-reranker-v2-m3 | MIT | FlagEmbedding | Cross-encoder reranking. |

**CPU-only rule:** the Alibaba Simple Application Server is CPU-only. Do not plan on running a 14B/32B model on it. Use Qwen2.5-7B Q4 via Ollama/llama.cpp, or OCR + a small text model. If the user needs better latency, deploy the model to a separate GPU instance and keep the app on the simple server.

**Why not Llama/Gemma:** Llama 3.x and Gemma use custom community licenses, not OSI-approved licenses. Qwen2.5 and Phi-4-mini are permissive. If the user explicitly allows community licenses, Llama 3.2-3B is a valid fallback.

### 2.3 RAG and vector search

| Component | Choice | License | Notes |
|---|---|---|---|
| BM25 | rank_bm25 | MIT | Lexical retrieval. |
| Embeddings | sentence-transformers + BGE-M3 | Apache 2.0 / MIT | CPU-friendly. |
| Vector DB | Qdrant | Apache 2.0 | Docker service; persistent volume. |
| Reranker | FlagEmbedding BGE-reranker-v2-m3 | Apache 2.0 / MIT | Top-20 rerank. |
| Fusion | Reciprocal Rank Fusion | — | Implemented in-house. |
| Chunking | Custom 400–600 token chunks | — | Section metadata preserved. |

Do not use LangChain/LlamaIndex as a hard dependency; a small custom retrieval pipeline is easier to test and license. If you use them, keep them behind an interface.

### 2.4 PDF and OCR

| Component | Choice | License | Notes |
|---|---|---|---|
| Text PDF | pypdf + pdfplumber | BSD-3 / MIT | Text and tables. |
| Scanned PDF | pypdfium2 + PaddleOCR | BSD-3 / Apache 2.0 | Render pages, OCR. |
| Image OCR | PaddleOCR (CPU) | Apache 2.0 | Better than Tesseract for mixed text. |
| Fallback OCR | Tesseract | Apache 2.0 | If PaddleOCR is too heavy. |
| Document parsing | Docling | MIT | Optional; verify the license. |

**Do not use PyMuPDF** in the app: it is AGPL/commercial. Use pypdfium2, pypdf, and pdfplumber instead.

### 2.5 Evaluation

| Component | Choice | License | Role |
|---|---|---|---|
| LLM observability + eval UI | Arize Phoenix | Apache 2.0 | Traces, datasets, experiments, evaluators. |
| RAG metrics | Ragas | Apache 2.0 | Faithfulness, answer relevancy, context precision/recall. |
| Prompt comparison | Promptfoo | MIT | A/B/C prompt variants, custom graders. |
| LLM evaluation | DeepEval | MIT | Custom metrics, LLM-as-judge. |
| RAG triad (optional) | TruLens | MIT | Groundedness, relevance, coherence. |
| Judge model | Local Qwen2.5 via Ollama/vLLM | Apache 2.0 | No proprietary judge API. |

### 2.6 Observability

| Component | Choice | License | Role |
|---|---|---|---|
| Tracing SDK | OpenTelemetry Python | Apache 2.0 | Spans for tools, retrieval, model calls. |
| Collector | OpenTelemetry Collector | Apache 2.0 | Receive OTLP, export to Phoenix/SigNoz. |
| LLM traces | Arize Phoenix | Apache 2.0 | Primary LLM observability. |
| Full-stack (optional) | SigNoz | Apache 2.0 | Logs, metrics, traces in one UI. |
| Logs (light) | Docker json-file + `docker compose logs` | — | No extra service. |
| Logs (full) | Loki + Promtail | AGPL v3 | Centralised logs; separate service. |
| Metrics (light) | node_exporter + Prometheus | Apache 2.0 | Host metrics. |
| Dashboards (full) | Grafana | AGPL v3 | Dashboards; separate service. |
| Uptime | Uptime Kuma | MIT | `/health` checks. |
| Error tracking (optional) | Sentry self-hosted | FSL (not OSI) | Skip for strict open-source; use Phoenix + logs. |

**Minimal observability:** Phoenix + Uptime Kuma + Docker logs. **Full observability:** Phoenix + SigNoz (or Grafana/Prometheus/Loki) + Uptime Kuma.

### 2.7 Infra and ops

| Component | Choice | License |
|---|---|---|
| OS | Ubuntu 24.04 LTS | Apache 2.0 / various |
| Container runtime | Docker Engine + Compose v2 | Apache 2.0 |
| Reverse proxy | Caddy | Apache 2.0 |
| TLS | Let's Encrypt | Free CA |
| Firewall | UFW + Alibaba security group | GPL v2 / proprietary |
| Brute-force protection | fail2ban | GPL v2 |
| Backup | rclone or restic to Alibaba OSS | MIT / BSD-2 |
| Secret scanning | gitleaks | MIT |
| Dependency scanning | pip-audit, Trivy | Apache 2.0 |
| SBOM | Syft | Apache 2.0 |
| CI | GitHub Actions | GitHub-hosted; actions are open-source |

### 2.8 License matrix (summary)

- **Permissive (preferred):** MIT, Apache 2.0, BSD, ISC, PSF.
- **Weak copyleft (separate services only):** MPL 2.0.
- **Strong copyleft (separate services only, document it):** AGPL v3 (Grafana, Loki, Tempo), GPL v2 (UFW, fail2ban, Poppler).
- **Avoid in the app:** AGPL/SSPL libraries linked into the app (e.g., PyMuPDF, Redis).
- **Avoid entirely:** proprietary SDKs, hosted eval services, closed-source models.

## 3. Alibaba Cloud Simple Application Server

### 3.1 Recommended server

| Item | Minimum | Recommended |
|---|---|---|
| vCPU | 2 | 4 |
| RAM | 4 GB | 8 GB |
| Disk | 40 GB SSD | 80 GB SSD |
| Region | Singapore | Singapore |
| OS | Ubuntu 24.04 LTS | Ubuntu 24.04 LTS |

**Why 8 GB:** the app, Ollama (7B Q4 ≈ 5 GB), Qdrant, and Phoenix together need more than 4 GB. If the server has 4 GB, run the model on a separate GPU/CPU instance and keep only the app, Qdrant, and Phoenix on the server.

### 3.2 OS and Docker

```bash
sudo apt update && sudo apt upgrade -y
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
newgrp docker
docker --version
docker compose version
```

### 3.3 Domain and TLS

- Register a domain (e.g., `bidabida.ph`, `bidabida.app`).
- Create DNS A records:
  - `app.bidabida.example` → server public IP
  - `phoenix.bidabida.example` → server public IP (optional; restrict access)
- Caddy obtains Let's Encrypt certificates automatically.

### 3.4 Docker Compose topology

```yaml
services:
  app:
    build: .
    env_file: .env
    ports: ["8000:8000"]
    depends_on: [qdrant, ollama]
  qdrant:
    image: qdrant/qdrant:v1.12.0
    volumes: [qdrant_data:/qdrant/storage]
  ollama:
    image: ollama/ollama:0.5.0
    volumes: [ollama_data:/root/.ollama]
    environment: [OLLAMA_HOST=0.0.0.0:11434]
  phoenix:
    image: arizeai/phoenix:latest
    ports: ["6006:6006"]
    volumes: [phoenix_data:/app/.local/share/phoenix]
  caddy:
    image: caddy:2.8
    ports: ["80:80", "443:443"]
    volumes: [./Caddyfile:/etc/caddy/Caddyfile, caddy_data:/data, caddy_config:/config]
  uptime-kuma:
    image: louislam/uptime-kuma:1
    volumes: [uptime_data:/app/data]
volumes:
  qdrant_data:
  ollama_data:
  phoenix_data:
  caddy_data:
  caddy_config:
  uptime_data:
```

**Note:** pin the image tags to the versions you test. Do not use `latest` in production. Verify the Phoenix image tag and OTLP ports in the Phoenix docs.

### 3.5 Caddyfile

```caddy
app.bidabida.example {
    reverse_proxy app:8000
}

phoenix.bidabida.example {
    basicauth {
        phoenix <bcrypt-hash>
    }
    reverse_proxy phoenix:6006
}
```

Use `caddy hash-password` to generate the bcrypt hash. Do not expose Phoenix publicly without auth.

### 3.6 Firewall

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

In the Alibaba Cloud console, allow 22 (your IP only), 80, and 443. Deny everything else.

### 3.7 Persistence and backups

- Docker named volumes for Qdrant, Ollama models, Phoenix, Caddy, Uptime Kuma.
- Back up the volumes and the `evals/results/` directory to Alibaba OSS with `rclone` or `restic`.
- Test a restore at least once before the demo.

### 3.8 Secrets

- `.env` lives on the server, outside Git.
- Use `docker compose --env-file .env`.
- Never commit `.env`, model weights, or tokens.
- Rotate the Phoenix basic-auth password and any admin token.

### 3.9 Health checks and uptime

- App: `GET /health` returns 200 when the model, Qdrant, and rule index are available.
- Docker healthchecks for `app`, `qdrant`, `ollama`, `phoenix`.
- Uptime Kuma monitors `https://app.bidabida.example/health` every minute.

### 3.10 Deploy and rollback

```bash
# deploy
cd /opt/bidabida
git pull --ff-only
docker compose pull
docker compose up -d --build
docker compose ps
docker compose logs -f --tail=200

# rollback
git checkout <last-good-tag>
docker compose up -d --build
```

### 3.11 Cost estimate

| Item | Estimate |
|---|---|
| Alibaba Simple Application Server (4 vCPU/8 GB, Singapore) | ~$10–20/mo (verify current pricing) |
| Domain | ~$10–15/yr |
| Alibaba OSS backups | <$1/mo |
| Model API | $0 (local open-source model) |
| **Total** | **~$10–20/mo** |

## 4. Eval and observability design

### 4.1 Arize Phoenix

- Run Phoenix as a Docker service on the same server.
- The app exports OTLP traces to Phoenix on port 4318 (HTTP).
- Use the Phoenix Python SDK to log datasets, experiments, and evaluators.
- Store the golden RAG set and agent scenarios as Phoenix datasets.
- Run prompt variants as Phoenix experiments; compare faithfulness, citation accuracy, and safety.
- Keep the Phoenix UI behind basic auth or an SSH tunnel.

### 4.2 Ragas

- Run Ragas as a batch job after each retrieval change.
- Metrics: faithfulness, answer relevancy, context precision, context recall.
- Use the local Qwen2.5 model as the judge; do not use a proprietary API.
- Store results in `evals/results/<date>/ragas.csv` and import into Phoenix.

### 4.3 Promptfoo

- Use Promptfoo for the required prompt-variant comparison (A/B/C).
- Store the prompt variants in `app/prompts/` and the test inputs in `evals/promptfoo/`.
- Custom graders check citation IDs, JSON validity, and the disclaimer.
- Store the comparison table in `evals/results/<date>/prompt_variants.md`.

### 4.4 DeepEval

- Use DeepEval for custom metrics: eligibility verdict accuracy, unsafe-advice rate, refusal accuracy.
- Run it as a batch job with the local judge model.
- Store results in `evals/results/<date>/deepeval.json`.

### 4.5 OpenTelemetry

- Instrument every tool call, retrieval, and model call with a span.
- Add attributes: `tool.name`, `retrieval.hits`, `model.name`, `prompt.variant`, `latency_ms`, `status`.
- Never add document text, PII, or secrets to span attributes.

### 4.6 SigNoz or Grafana

- **Light:** skip SigNoz; use Phoenix for LLM traces and Docker logs for app logs.
- **Full:** deploy SigNoz via its official Docker Compose; point the OTel Collector at it. Or deploy Grafana + Prometheus + Loki + Tempo.
- Do not run both SigNoz and Grafana unless the server has 16 GB RAM.

### 4.7 Uptime Kuma

- Monitor `/health` every minute.
- Add a status page at `https://status.bidabida.example` (optional).
- Alert via email or a webhook.

### 4.8 Data flow

```
App (OTel SDK) --> OTLP --> Phoenix (traces, evals)
App (structlog) --> Loki --> Grafana (logs, optional)
Host --> node_exporter --> Prometheus --> Grafana (metrics, optional)
App /health --> Uptime Kuma (uptime)
Eval jobs --> CSV/JSON --> Phoenix datasets/experiments
```

### 4.9 What to record

| Field | Why |
|---|---|
| `trace_id`, `span_id` | Correlate a request across tools and model calls. |
| `prompt.variant` | Compare A/B/C. |
| `model.name`, `model.quantization` | Track quality and latency. |
| `tool.name`, `tool.status` | Measure tool accuracy and failures. |
| `retrieval.hits`, `citation.ids` | Measure citation faithfulness. |
| `latency_ms`, `token_count` | Track cost and performance. |
| `verdict`, `check.status` | Evaluate the report. |
| `error.type` | Debug failures. |

No document text, no PII, no secrets.

### 4.10 Eval cadence

- After every prompt change.
- After every tool or retriever change.
- Before every demo.
- Store results by date: `evals/results/YYYY-MM-DD/`.
- Keep the baseline table and the after table.

## 5. Build order (Week 23)

| Day | Work | Output |
|---|---|---|
| 1 | Scaffold repo; install Docker; run Qdrant, Ollama, Phoenix locally. | `docker compose up` works; Phoenix UI loads. |
| 2 | Ingest the rule corpus; build BM25 + BGE-M3 + Qdrant; test retrieval. | Retrieval hits with citations. |
| 3 | Implement the six tools; unit tests. | Typed tool results. |
| 4 | Implement extraction with Qwen2.5; JSON schema; confidence. | Structured extraction. |
| 5 | Implement the planner, memory, guardrails. | End-to-end flow. |
| 6 | Build Chainlit UI; report rendering. | Usable UI. |
| 7 | Instrument OTel; export to Phoenix. | Traces visible in Phoenix. |
| 8 | Build the 24-question golden set and 20 scenarios. | Eval datasets. |
| 9 | Run Ragas, Promptfoo, DeepEval; baseline vs BidaBida. | Results tables. |
| 10 | Targeted improvement; failure case. | Before/after evidence. |
| 11 | Docker Compose + Caddy; deploy to Alibaba. | Public URL. |
| 12 | Uptime Kuma; backups; monitoring. | Operational stack. |
| 13 | Documentation; demo video. | Final evidence. |
| 14 | Final review; submission. | Complete repo. |

### 5.1 Definition of done

- [ ] `docker compose up` starts the app, Qdrant, Ollama, Phoenix, Caddy, and Uptime Kuma.
- [ ] All six tools have unit tests and pass.
- [ ] RAG returns citations for every flag.
- [ ] The planner handles missing information and tool failure.
- [ ] Guardrails fire on prompt injection, unsafe requests, and PII.
- [ ] Phoenix shows traces for a real request.
- [ ] Ragas, Promptfoo, and DeepEval results are stored.
- [ ] The app is reachable over HTTPS.
- [ ] Uptime Kuma checks `/health`.
- [ ] Backups are configured and tested.
- [ ] README and documentation are updated.
- [ ] The demo video shows a guardrail firing and a graceful failure.

## 6. Coding conventions

- Python 3.12; type hints on every public function; Pydantic models at the boundaries.
- One tool per file; small functions; no network calls inside a tool.
- Config via `pydantic-settings`; no hard-coded model names, paths, or thresholds.
- `structlog` JSON logs; no PII; no document text.
- OTel span per tool, retrieval, and model call.
- `pytest` + `pytest-asyncio`; tests never call the network; use fixtures and mocks.
- `ruff` for lint/format; `mypy` for type checking; `pre-commit` hooks.
- Conventional commits; `main` branch; PRs for changes; no force push.
- Pin dependencies in `requirements.txt` with hashes where possible.

## 7. Security and responsible AI

- **Prompt injection:** treat documents as data; injection classifier; restricted mode; log the event.
- **PII:** redact before logging; no document text in traces; session-only storage.
- **Rate limiting:** SlowAPI or Caddy; limit per IP and per session.
- **Secrets:** environment variables; Docker secrets; no Git.
- **Dependency scanning:** `pip-audit`, Trivy, Syft, gitleaks in CI.
- **Container security:** non-root user; read-only filesystem; drop capabilities; pin image tags.
- **Network:** UFW; Alibaba security group; fail2ban; SSH keys only.
- **Model:** local open-source model; no proprietary API; no data sent to a third party.

## 8. Do not do

- Do not use OpenAI, Anthropic, Google, Cohere, or any proprietary SDK/API.
- Do not use Langfuse Cloud, Phoenix Cloud, or any hosted eval/observability service.
- Do not use Redis (RSALv2/SSPL); use Valkey or diskcache.
- Do not use PyMuPDF (AGPL/commercial); use pypdfium2, pypdf, pdfplumber.
- Do not use Grafana/Loki inside the app process; run them as separate services.
- Do not commit `.env`, model weights, tokens, or PII.
- Do not modify `requirements/`.
- Do not add real agency names to synthetic violations.
- Do not claim eval results that were not run.
- Do not deploy without the user's domain, DNS, and approval.

## 9. Open questions for the user

1. **Server size:** 2 vCPU/4 GB, 4 vCPU/8 GB, or 8 vCPU/16 GB?
2. **GPU:** CPU-only, or a separate GPU instance for the LLM?
3. **Model:** Qwen2.5-7B-Instruct (Apache 2.0) or Phi-4-mini-Instruct (MIT)?
4. **Observability:** Phoenix only, or Phoenix + SigNoz/Grafana?
5. **Domain:** do you have a domain for `app.` and `phoenix.`?
6. **Region:** Singapore or Hong Kong?
7. **Backups:** Alibaba OSS, or local volumes only?
8. **CI/CD:** GitHub Actions, or manual `git pull` + `docker compose up`?
9. **Data:** which pilot agency and which 20–40 TORs?
10. **License:** MIT is chosen; confirm it is acceptable for the AIM submission.

## 10. References

- Arize Phoenix: https://docs.arize.com/phoenix
- Ragas: https://docs.ragas.io
- Promptfoo: https://promptfoo.dev
- DeepEval: https://deepeval.confident-ai.com
- OpenTelemetry: https://opentelemetry.io
- SigNoz: https://signoz.io/docs
- Uptime Kuma: https://github.com/louislam/uptime-kuma
- Caddy: https://caddyserver.com/docs
- Ollama: https://ollama.com
- vLLM: https://docs.vllm.ai
- Qwen2.5: https://qwenlm.github.io/blog/qwen2.5/
- Qdrant: https://qdrant.tech/documentation
- PaddleOCR: https://github.com/PaddlePaddle/PaddleOCR
- Docling: https://github.com/DS4SD/docling
- BGE-M3: https://huggingface.co/BAAI/bge-m3
- Valkey: https://valkey.io
- Alibaba Cloud Simple Application Server: https://www.alibabacloud.com/product/swas
- rclone: https://rclone.org
- restic: https://restic.net
