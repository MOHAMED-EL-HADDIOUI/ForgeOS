# ForgeOS — Agent Instructions

## Setup
- `cp .env.example .env` then fill `LLM_API_KEY`, `GITHUB_PAT`. Never commit `.env` or real secrets.
- All settings via env (`apps/api/config.py`, pydantic-settings, `env_file=".env"`). No secrets in code.
- Start infra: `make up` (= `docker compose -f infrastructure/compose/docker-compose.yml up -d`). Needs Docker Desktop running first (Windows: also ensure `git` on PATH).
- API `http://localhost:8000/docs`, web `http://localhost:3000`.

## Layout (monorepo)
- `apps/api/` — FastAPI, all routes versioned `/api/v1` (`main.py`); long-running work via Celery (`celery_app.py`, `tasks.py`), never in HTTP handlers. SSE run events at `GET /api/v1/runs/{id}/events`.
- `apps/web/` — Next.js 16 + React 19, vitest (`npm test -- --run`).
- `services/agent/` (planner/coding + `specialized.py`: analyst/review/security/test/docs), `services/indexer/` (tree-sitter + pgvector knowledge graph), `services/executor/sandbox.py` (Docker sandbox + 9-gate `VerificationEngine`), `services/evaluator/`, `services/github/` (PAT clone/branch/push/PR).
- `packages/types/contracts.py` (shared Pydantic contracts), `packages/config/policies.py` (execution policies), `packages/sdk/` (Python client + CLI), `packages/observability/metrics.py` (`/metrics`).
- `forgeos-demo-target/` — deterministic bug: `discount == 100` raises `ZeroDivisionError` (`orders.py:19`). `pytest -q` there: 2 fail pre-fix, green post-fix.
- `infrastructure/compose/docker-compose.yml` — postgres (pgvector:pg16), redis, api, worker (mounts docker.sock for sandboxes), web.

## Commands (match CI: `test.yml`, `lint.yml`, `security.yml`)
- Backend: `python -m pytest tests/unit tests/integration -q` (also `make test`). Single test: `python -m pytest tests/unit/<file>::<test> -q`.
- Frontend: `npm --prefix apps/web install && npm --prefix apps/web test -- --run` (needs at least one `*.test.ts`; see `apps/web/demo.test.ts`).
- Lint: `ruff check apps/api services packages tests` (ruff pinned `==0.16.6` in `lint.yml`; rules in `pyproject.toml`) then `mypy apps/api services || true`; web: `npx --prefix apps/web tsc --noEmit || true` (pre-existing Next-16 type noise, non-gating).
- Security: `bandit -r apps/api services -q || true`; `semgrep --config auto apps/api services --error || true`.
- Focused checks: `python -m packages.sdk.cli analyze <dir>` (analyst), `python -m packages.sdk.cli verify <dir>` (9-gate engine).
- Demo E2E (needs Ollama at `localhost:11434`, `FORGE_DEMO_MODEL`): `python tests/live_demo_run.py`; writes `tests/last_demo_report.json` (gitignored).
- DB: Alembic `script_location = apps/api/alembic`, migrations in `apps/api/alembic/versions/` (`0001_baseline`, `0002_phase2_schema`).

## Rules that matter here
- Never modify the default branch; PR flow only (`GITHUB_DEFAULT_BRANCH_POLICY=never-modify-default`). Approval checkpoints: `write_code` → execute, `pr` → create PR (`POST /api/v1/runs/{id}/approve`).
- Model execution capped at `SAFE_EXECUTION` (`packages/config/policies.py`); `DENY_COMMAND_PREFIXES` enforced, tools confined to repo workspace. Secrets/PATs/docker.sock never reach the model.
- Verification order in `VerificationEngine.verify`: format → lint → unit → integration → typecheck → static → security → regression → agent review. Never report "verified" unless gates actually ran green; never invent test counts.
- Conventional commits (`feat/fix/refactor/test/docs/chore/security/perf`); DONE = impl + tests + error handling + security note + logs + docs + green CI + working user flow.
- Design sources of truth: `docs/architecture/initial-architecture.md`, `docs/adr/ADR-001..006`, `docs/roadmap.md` (M1 + Phase 2 done; Phase 3 open). API docs auto-generated (OpenAPI); contracts in `packages/types/contracts.py`.
