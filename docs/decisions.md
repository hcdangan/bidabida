# Decision Log

| Date | Decision | Alternatives | Rationale | Consequences |
|---|---|---|---|---|
| 2026-12-24 | Use Alibaba Cloud SWAS 2 vCPU / 2 GB / 40 GB, ~$8/month | 1 GB SAS, Oracle Always Free, Vercel, Supabase | User wants to avoid spending; 2 GB gives headroom; Oracle/Vercel/Supabase ruled out | Server is SWAS, not ECS; Workbench CLI is not supported; use SSH |
| 2026-12-24 | Use Ubuntu 26.04 LTS | Debian 12.10, Alibaba Cloud Linux, Rocky/Alma, CentOS Stream, Windows | Best Docker/Python support and long-term updates | Server already runs Ubuntu 26.04.1 |
| 2026-12-24 | Use standard SSH with alias `alibaba-swas` | Workbench CLI, public SSH without alias | SWAS is not supported by Workbench; alias keeps the IP out of commands | Key `~/.ssh/alibaba_swas`; never commit |
| 2026-12-24 | LongCat primary, DeepSeek fallback | Single provider, local Qwen | Existing subscriptions; fallback adds resilience without local RAM | Router records provider/fallback; eval includes fallback scenarios |
| 2026-12-24 | LangSmith for telemetry/evals | Arize Phoenix on server, custom logger | Hosted, zero server RAM; free tier capped; export evidence | Proprietary exception; export to `evals/results/` |
| 2026-12-24 | English-only app | English + Filipino | User decision; simpler prompts, embeddings, OCR, evals | No Filipino summary in the MVP |
| 2026-12-24 | Lean stack: fastembed, LanceDB/NumPy, SQLite, diskcache | sentence-transformers, Qdrant, Postgres, Valkey | Fits 2 GB; avoids heavy services | No local LLM, no Phoenix/Qdrant on the server |
| 2026-12-24 | No accounts in the MVP | Accounts + Postgres + auth service | Anonymous sessions + rate limits; privacy and scope | Optional accounts later |
| 2026-12-24 | MIT license | Apache-2.0, GPL, source-available | Permissive; standard for a capstone | Proprietary exceptions documented; AIM logo excluded |
| 2026-12-24 | Golden dataset: 24 RAG questions, 20 scenarios | Ad-hoc testing | Objective evaluation; rubric requirement | Fill and review before the final run |
| 2026-12-24 | Token abuse and injection protections | None | Rubric bonus and safety | Rate limits, quotas, budget guard, classifier, two-model isolation |
| 2026-12-24 | CI gates: lint, format, types, layered tests, spec verifier, lock, secrets, Docker build | Manual testing only | Catch contract drift and supply-chain issues early | GitHub Actions required checks; branch protection script |
