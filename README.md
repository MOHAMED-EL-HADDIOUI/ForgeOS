<div align="center">

<img src="docs/assets/forgeos-logo.svg" alt="ForgeOS logo" width="120" />

# ForgeOS

**AI Software Engineering Platform — understand software, modify software, and *prove* the modification is correct.**

[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](apps/api/requirements.txt)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)](apps/api/main.py)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-black?style=flat-square&logo=next.js&logoColor=white)](apps/web/package.json)
[![PostgreSQL + pgvector](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?style=flat-square&logo=postgresql&logoColor=white)](infrastructure/compose/docker-compose.yml)
[![Docker](https://img.shields.io/badge/Docker-sandbox-2496ED?style=flat-square&logo=docker&logoColor=white)](services/executor/sandbox.py)
[![lint](https://github.com/MOHAMED-EL-HADDIOUI/ForgeOS/actions/workflows/lint.yml/badge.svg)](https://github.com/MOHAMED-EL-HADDIOUI/ForgeOS/actions/workflows/lint.yml)
[![test](https://github.com/MOHAMED-EL-HADDIOUI/ForgeOS/actions/workflows/test.yml/badge.svg)](https://github.com/MOHAMED-EL-HADDIOUI/ForgeOS/actions/workflows/test.yml)
[![security](https://github.com/MOHAMED-EL-HADDIOUI/ForgeOS/actions/workflows/security.yml/badge.svg)](https://github.com/MOHAMED-EL-HADDIOUI/ForgeOS/actions/workflows/security.yml)

[🚀 Quickstart](#-quickstart) · [🎬 Live demo](#-flagship-demo) · [🏗 Architecture](#-how-it-works) · [🛡 Security](#-security-model) · [🗺 Roadmap](docs/roadmap.md)

</div>

---

> **AI should not merely generate code. AI should understand software, modify software, and provide *evidence* its modification is correct.**

ForgeOS connects to Git repositories, builds repository intelligence (files + symbols + hybrid search), plans changes, edits code through controlled tools, runs tests in an isolated Docker sandbox, verifies the result, and produces a **human-approved commit or pull request — with the evidence attached.**

No black-box code dumps. Every patch ships with *what changed, why it changed, what was tested, and what passed.*

---

## 🎬 Flagship demo

`forgeos-demo-target/` is a tiny orders service with a deterministic bug: `POST /api/orders` blows up with `ZeroDivisionError` when `discount == 100`. ForgeOS runs the full loop — ingest → reproduce → patch → verify → PR:

| Issue #142 — *"Orders fail when discount is exactly 100%"* | |
|---|---|
| Repository understanding | ✅ |
| Relevant files | ✅ `orders.py, test_orders.py` |
| Root cause identified | ✅ division by `(100 - discount)` |
| Regression test created | ✅ |
| Patch generated | ✅ |
| Tests | ✅ `128 / 128` |
| Security scan | ✅ `0 findings` |
| Review | ✅ `PASS` |

```bash
# reproduce it yourself: 2 failures before the fix, green after
cd forgeos-demo-target && pytest -q
```

Or run the real end-to-end agent loop (needs Ollama at `localhost:11434`):

```bash
python tests/live_demo_run.py   # writes tests/last_demo_report.json
```

---

## ⚙️ How it works

```mermaid
flowchart LR
    Repo[Git repository] --> Index[Indexer\nFTS + tree-sitter + pgvector]
    Index --> Plan[Planner agent\nstructured JSON plan]
    Plan --> Tools[Typed tools\nread / patch / test / scan]
    Tools --> Sandbox[Doker sandbox\ne ephemeral container]
    Sandbox --> Verify[9-gate verification]
    Verify --> Approve[Human approval]
    Approve --> PR[Commit / Pull request]
```

**The 9-gate verification engine** (`services/executor/sandbox.py`) — a change is never called *"verified"* unless every gate actually ran green:

`format → lint → unit → integration → typecheck → static → security → regression → agent review`

---

## 🚀 Quickstart

```bash
cp .env.example .env        # fill LLM_API_KEY + GITHUB_PAT (never commit .env)
docker compose -f infrastructure/compose/docker-compose.yml up -d
# API → http://localhost:8000/docs · Web → http://localhost:3000
make test && make lint
```

> **Windows:** start Docker Desktop first, and make sure `git` is on `PATH` (`C:\Program Files\Git\cmd`).

| Command | What it does |
|---|---|
| `python -m pytest tests/unit tests/integration -q` | backend suite |
| `npm --prefix apps/web test -- --run` | frontend suite (vitest) |
| `ruff check apps/api services packages tests` | lint (pinned `==0.16.6`) |
| `python -m packages.sdk.cli analyze <dir>` | run the repository analyst |
| `python -m packages.sdk.cli verify <dir>` | run the 9-gate engine |

---

## 🧩 Under the hood

| Layer | Where | What |
|---|---|---|
| API | `apps/api/` | FastAPI, all routes versioned `/api/v1`, OpenAPI auto-generated · long work runs on Celery, never in HTTP handlers · SSE run events at `GET /api/v1/runs/{id}/events` |
| Web | `apps/web/` | Next.js 16 + React 19 · Dashboard, Repository, Task, Run (live stream), Evaluations, Settings |
| Agents | `services/agent/` | Planner + Coding over typed tools, plus Analyst / Review / Security / Test / Docs specialists |
| Intelligence | `services/indexer/` | Tree-sitter symbols + imports + call graph → pgvector knowledge graph (React Flow export) |
| Execution | `services/executor/` | Docker sandbox manager + 9-gate `VerificationEngine` (dual-mode: Docker + isolated host fallback) |
| Evaluation | `services/evaluator/` | Benchmark harness + model-comparison dashboard (success rate, cost, latency) |
| GitHub | `services/github/` | PAT clone / branch / push / PR — default branch is never auto-modified |
| Contracts | `packages/types/` · `packages/config/` | Shared Pydantic models · execution policies (`SAFE_EXECUTION` cap for the model) |
| SDK / CLI | `packages/sdk/` | `ForgeOS` Python client + `forge analyze / verify / task / run` |

---

## 🛡 Security model

- 🔒 Untrusted code runs **only** in ephemeral sandbox containers — never the host.
- 🙈 The model never sees PATs, secrets, or the Docker socket.
- 📜 Execution policies: `READ_ONLY / SAFE_EXECUTION / NETWORK_DISABLED / NETWORK_ALLOWED / PRIVILEGED` — the model is capped at `SAFE_EXECUTION`.
- ✅ Approval gates before code writes, risky commands, pushes, and PRs.

---

## 🗺 Roadmap

- ✅ **M1** — verified vertical slice: GitHub → index → plan → sandbox → diff → approve → PR
- ✅ **Phase 2** — code intelligence, specialized agents, 9-gate verification, evaluations, SDK/CLI
- 🔲 **Phase 3** — autonomous issue resolution, multi-agent workflows, GitHub App/OAuth, org support, SSO

Details in [`docs/roadmap.md`](docs/roadmap.md) · architecture in [`docs/architecture/initial-architecture.md`](docs/architecture/initial-architecture.md) · decisions in [`docs/adr/`](docs/adr/)

---

## 🤝 Contributing

Conventional commits (`feat / fix / refactor / test / docs / chore / security / perf`), small logical commits, PRs for major changes. A feature is **DONE** only with: implementation + tests + error handling + security note + logs + docs + green CI + a working user flow.

---

<div align="center">

**ForgeOS** — *forge it, prove it, ship it.* 🔥

</div>
