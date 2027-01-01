# HANDOVER — BidaBida Capstone

> **Read this first if you are a new agent or starting a new session.**
> This file is the **current-state handover**: what exists, what is decided, what is next, and what not to do.
> `AGENTS.md` is the build guide. `docs/runbook.md` is the deployment guide. Keep this file short and update it at the end of every meaningful step.

| Field | Value |
|---|---|
| **Project** | BidaBida — government bid-readiness and tender-compliance copilot for Philippine MSMEs |
| **Assignment** | Asian Institute of Management — Post-Graduate Certificate in Generative AI and Agentic AI, Capstone (Pillar 5, Weeks 23–24) |
| **Repository** | https://github.com/hcdangan/bidabida (public, MIT) |
| **Workspace** | `D:\code\BidaBida` |
| **Last updated** | 2027-01-01 |
| **Status** | Implemented workflow (tools, RAG, LangGraph planner, guardrails, report builder) deployed and healthy at the public URL; golden dataset and retrieval baseline done; live-model evals and demo video pending; model API keys still empty on the server |
| **Language** | English-only |
| **License** | MIT; AIM logo and third-party content excluded |

> The old `D:\code\Capstone Tmp` folder is empty and locked by the session. The real project is `D:\code\BidaBida`.

---

## 1. One-minute summary

BidaBida reads a Philippine government bidding document or TOR, extracts the eligibility, documentary, deadline, and budget requirements, checks them against RA 9184/IRR and the supplier profile, and returns a cited bid-readiness report. It has six deterministic tools, RAG with citations, a planner, session memory, guardrails, and a LongCat → DeepSeek model fallback. The final deployment target is a **2 vCPU / 2 GB / 40 GB Alibaba Cloud SWAS** instance running Docker, with **LangSmith** for telemetry/evals and an English-only UI.

The documentation, scaffold, and shared proxy are complete. The server is prepared and the BidaBida scaffold is deployed at https://bida.47.236.85.46.nip.io. The six tools, the RAG pipeline, the LangGraph planner, the guardrails, and the report builder are implemented, and `POST /api/analyze` runs the workflow. The 24-question golden dataset, the 20 scenarios, and an offline retrieval baseline are done. Live-model evals, LangSmith exports, and the demo video are **not done yet**.

---

## 2. Current state

### Exists

- `BidaBida_Capstone_Project_Documentation_v2.0.docx` — 49 pages, ~16,300 words, 69 tables.
- `docs/preview/BidaBida_Capstone_Project_Documentation_v2.0.pdf` — PDF preview.
- `docs/architecture/bidabida_architecture.png` — final architecture figure.
- `README.md` — project overview, architecture, deployment, license, proprietary exceptions.
- `AGENTS.md` — build guide: final architecture, 2 GB constraints, model router, LangSmith, golden dataset, coding rules.
- `docs/runbook.md` — SWAS SSH deployment runbook.
- `LICENSE` — MIT.
- `.gitignore` — ignores `requirements/`, `.env`, Python caches, and SSH key patterns.
- `app/` scaffold — FastAPI app factory, config, logging, telemetry, API routes, agent, models, tools, RAG, prompts, schemas, report, guardrails, optional Gradio UI.
- `Dockerfile`, `docker-compose.yml`, `Caddyfile`, `pyproject.toml`, `requirements*.txt`, `.env.example`, `Makefile`.
- `tests/` — health, schema, tool, and guardrail tests.
- `evals/` — golden dataset templates, judge prompt, eval entrypoints.
- `docs/decisions.md` — decision log.
- Public GitHub repo with the commits listed in Section 11.

### Does not exist yet

- Live-model evaluation results and LangSmith exports (`evals/results/retrieval_baseline.md` is the offline baseline only).
- The demo video.
- Filled prompt variants (`evals/prompt_variants.yaml` still points at prompt files that do not exist yet).
- Docker on the server; `/opt/bidabida`; server `.env`.

### Server

| Item | Value |
|---|---|
| Product | Alibaba Cloud Simple Application Server (SWAS) — **not ECS** |
| Plan | 2 vCPU / 2 GB RAM / 40 GB ESSD, ~$8/month |
| Public IP | `47.236.85.46` |
| SSH alias | `alibaba-swas` |
| User / port | `root` / `22` |
| SSH key | `~/.ssh/alibaba_swas` |
| OS | Ubuntu 26.04.1 LTS |
| Hostname | `iZt4n1576okzh2ybrspbn5Z` |
| Docker | Installed (29.10.2); shared Caddy proxy running |
| Public URL | https://bida.47.236.85.46.nip.io |
| Workbench CLI | **Not supported for SWAS** — use SSH |

The SSH alias is in `~/.ssh/config` and has been tested. The private key is **never** committed.

---

## 3. Final architecture decisions

| Decision | Choice | Rationale |
|---|---|---|
| Host | Alibaba Cloud SWAS 2 vCPU / 2 GB / 40 GB, ~$8/month | User chose the 2 GB plan; avoids Oracle/Vercel/Supabase |
| OS | Ubuntu 26.04 LTS | Best Docker/Python support; server already runs 26.04.1 |
| Primary model | LongCat API | Existing subscription; OpenAI-compatible |
| Fallback model | DeepSeek API | Existing subscription; takes over on failure/token exhaustion |
| Telemetry/evals | LangSmith (hosted) | Zero server RAM; free tier capped; export evidence |
| Optional observability | Arize Phoenix on laptop/eval-only | Open-source; not on the 2 GB server |
| App stack | FastAPI + Gradio/simple UI, Pydantic, httpx/openai client | One process, one worker |
| Embeddings | `fastembed` + `bge-small-en-v1.5` (ONNX) | English-only; fits 2 GB |
| Vector search | LanceDB embedded or NumPy + BM25 | No Qdrant |
| Persistence | SQLite + diskcache | No Postgres/Valkey |
| OCR | Tesseract `eng` or RapidOCR (ONNX) | On demand |
| Reverse proxy | Caddy + Let's Encrypt | Automatic TLS |
| Language | English-only | User decision; simpler prompts/evals |
| Accounts | None in the MVP | Anonymous sessions + rate limits; privacy and scope |
| License | MIT | Permissive; proprietary exceptions documented |

**Proprietary exceptions:** LongCat API, DeepSeek API, LangSmith, Alibaba Cloud hosting. These are documented in the README and `AGENTS.md`.

---

## 4. Access and environment

- **SSH:** `ssh alibaba-swas` (alias in `~/.ssh/config`).
- **Key:** `~/.ssh/alibaba_swas`; never commit it; keep it private.
- **Server user:** `root`; port `22`.
- **App secrets:** LongCat, DeepSeek, and LangSmith keys will live in `/opt/bidabida/.env` on the server; `.env` is git-ignored.
- **No secrets in Git, logs, traces, screenshots, or chat.**
- **Public IP:** the runbook includes `47.236.85.46` for convenience. If you prefer not to publish it, remove it from `docs/runbook.md` and keep it only in `~/.ssh/config`.

---

## 5. What is done

- [x] Project concept and scope.
- [x] Full capstone documentation v2.0 (docx + PDF).
- [x] Architecture figure.
- [x] README with AIM logo and capstone statement.
- [x] `AGENTS.md` build guide.
- [x] `docs/runbook.md` deployment guide.
- [x] MIT license.
- [x] Public GitHub repo.
- [x] SSH alias and key; server reachable.
- [x] Server OS confirmed: Ubuntu 26.04.1 LTS.
- [x] 2 GB plan and Ubuntu 26.04 reflected in the docs.
- [x] Application scaffold (FastAPI, Docker Compose, Caddy, tests, eval templates).
- [x] CI gates and branch-protection tooling.
- [x] Shared Caddy proxy; server prepared; BidaBida scaffold deployed at https://bida.47.236.85.46.nip.io.
- [x] `DEPLOYMENT.md` for other projects on the shared host.

---

## 6. What is next

### Immediate

1. **Prepare the server** — done: Docker, UFW, fail2ban, swap, shared Caddy proxy, BidaBida deployed.
   - `ssh alibaba-swas`
   - `apt update && apt upgrade -y`
   - Install Docker: `curl -fsSL https://get.docker.com | sh`
   - `systemctl enable --now docker`
   - `ufw allow 22/tcp && ufw allow 80/tcp && ufw allow 443/tcp && ufw enable`
   - `apt install -y fail2ban && systemctl enable --now fail2ban`
   - `mkdir -p /opt/bidabida`
2. **Run the live-model evals:** Ragas/DeepEval/Promptfoo against LangSmith; export the results to `evals/results/`.
3. **Build the golden dataset:** 24 RAG questions, 20 scenarios, 3 prompt variants, fallback/abuse scenarios.
4. **Run the evals:** Ragas/DeepEval/Promptfoo; baseline vs BidaBida; export to `evals/results/`.
5. **Instrument OTel → LangSmith; review traces.**
6. **Deploy to the SWAS server; Caddy TLS; health check.**
7. **Record the 5-minute demo video.**
8. **Apply branch protection** with `scripts/apply-branch-protection.sh` after a green CI run.

### Build order (14 days)

| Day | Work |
|---|---|
| 1 | Server prep; scaffold; app + Caddy; LangSmith; model router |
| 2 | Rule corpus; fastembed + LanceDB/NumPy; retrieval |
| 3 | Six tools; unit tests |
| 4 | Extraction with LongCat; JSON schema; DeepSeek fallback |
| 5 | Planner, memory, guardrails |
| 6 | UI; report rendering |
| 7 | OTel → LangSmith; trace review |
| 8 | Golden dataset: 24 questions, 20 scenarios |
| 9 | Ragas/DeepEval/Promptfoo; baseline vs BidaBida |
| 10 | Targeted improvement; failure case; fallback eval |
| 11 | Deploy to SWAS; Caddy; health |
| 12 | Backups; monitoring; abuse/injection tests |
| 13 | Documentation; demo video |
| 14 | Final review; submission |

---

## 7. Open questions

1. **Domain:** a domain you own, or a free DDNS/nip.io hostname?
2. **Alibaba region:** Singapore (current server) or another?
3. **LangSmith free tier:** caps and retention; do we need a paid plan?
4. **Golden dataset:** can a second reader review the 24 questions and 20 scenarios?
5. **Backups:** Alibaba OSS or local snapshots?
6. **Uptime:** external free monitor or a cron healthcheck?
7. **CI:** GitHub Actions or manual deploy?
8. **Accounts:** confirm no accounts for the MVP.
9. **Server prep:** approve installing Docker and creating `/opt/bidabida`.

---

## 8. Do not do

- Do not use Oracle Cloud, Vercel, or Supabase.
- Do not use the Workbench CLI for SWAS; use standard SSH.
- Do not run a local LLM, Phoenix, or Qdrant on the 2 GB server.
- Do not use PyTorch or `sentence-transformers`; use `fastembed`/ONNX.
- Do not use PyMuPDF; use pypdf/pypdfium2/pdfplumber.
- Do not use Redis; use diskcache.
- Do not commit `.env`, API keys, private keys, or PII.
- Do not invent evaluation results.
- Do not modify `requirements/` (copyrighted AIM documents).
- Do not deploy without the user's approval.
- Do not use the AIM logo in a commercial product; it is a trademark.

---

## 9. Useful commands

```bash
# Repo
cd /d/code/BidaBida
git status
git log --oneline
git pull --ff-only

# Server
ssh alibaba-swas
ssh alibaba-swas 'hostname; cat /etc/os-release | head -3'

# Server setup (after approval)
ssh alibaba-swas 'apt update && apt upgrade -y'
ssh alibaba-swas 'curl -fsSL https://get.docker.com | sh'
ssh alibaba-swas 'docker compose version'

# Deploy (after the app exists)
ssh alibaba-swas 'cd /opt/bidabida && git pull --ff-only && docker compose pull && docker compose up -d --build && docker compose ps'

# Logs
ssh alibaba-swas 'cd /opt/bidabida && docker compose logs -f --tail=200'
```

---

## 10. Key files

| File | Purpose |
|---|---|
| `HANDOVER.md` | This file: current state and next actions |
| `AGENTS.md` | Build guide: architecture, constraints, coding rules |
| `docs/runbook.md` | Deployment and operations |
| `BidaBida_Capstone_Project_Documentation_v2.0.docx` | Full capstone documentation |
| `docs/preview/...pdf` | PDF preview |
| `docs/architecture/bidabida_architecture.png` | Architecture figure |
| `README.md` | Public project overview |
| `LICENSE` | MIT license |
| `requirements/` | Copyrighted AIM documents; git-ignored |

---

## 11. Session log

| Date | Change | Commit |
|---|---|---|
| 2026-12-24 | Read all files; explored alternatives; chose BidaBida | — |
| 2026-12-24 | Removed old project; created docs v1.0; public repo; README/LICENSE/logo | `a625fc5`, `72eee5b` |
| 2026-12-24 | Added `AGENTS.md` open-source build guide | `1e7f74a` |
| 2026-12-24 | Rebuilt docs v2.0: 1 GB Alibaba, LongCat/DeepSeek, LangSmith, English-only | `16737b1` |
| 2026-12-24 | Updated to 2 GB Alibaba ECS and Ubuntu 26.04 | `7a9478d`, `d7379e2` |
| 2026-12-24 | Added SWAS SSH runbook and deployment access | `5d90ecb` |
| 2026-12-24 | Added this handover | latest |
| 2026-12-24 | Scaffolded the app (FastAPI, Docker Compose, Caddy, tests, eval templates); 9 tests pass | latest |
| 2026-12-24 | Added CI gates, layered tests, spec verifier, secret scan, reproducible lock, branch-protection tooling | latest |
| 2026-12-24 | Added shared Caddy proxy, DEPLOYMENT.md, prepared SWAS server, deployed BidaBida scaffold | latest |
| 2026-12-28 | Rule corpus, six deterministic tools, and the RAG pipeline (embeddings, store, retriever, ingest) | `d880d11` |
| 2027-01-01 | LangGraph planner finished and wired into `POST /api/analyze`; `langgraph` added to `pyproject.toml`, `requirements.lock`, and `requirements-core.txt`; report builder and output validation completed; `ExtractedField` accepts list values; tests updated | this session |
| 2027-01-01 | Filled the 24-question RAG golden dataset and the 20 scenarios; added the offline retrieval baseline (`hit@5` 0.917, MRR 0.889) | this session |
| 2027-01-01 | Deployed the workflow to the SWAS server and rebuilt the image; `https://bida.47.236.85.46.nip.io` is healthy, `/api/analyze` returns 503 until the keys in `/opt/bidabida/.env` are filled in | `36238de` |

---

## 12. Maintenance rule

- Update this file at the end of every meaningful step or session.
- Keep it short: current state, decisions, next actions, blockers, open questions.
- Put detailed architecture in `AGENTS.md`, deployment steps in `docs/runbook.md`, and full design in the capstone documentation.
- Add a row to the session log for every meaningful change.
- Never put secrets, private keys, or PII in this file.

### Better suggestion

Use a **three-file split** so no single file becomes stale:

1. **`HANDOVER.md`** — current state, next actions, blockers, open questions (this file).
2. **`AGENTS.md`** — build rules, architecture, constraints, coding conventions.
3. **`docs/runbook.md`** — deployment and operations.

For major decisions, add a short **decision log** section here (or a future `docs/decisions.md`) with: date, decision, alternatives, rationale, and consequences. That keeps the handover short and the reasoning traceable.
