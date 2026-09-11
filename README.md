# ForgeOS — AI Software Engineering Platform

> AI should not merely generate code. AI should understand software, modify
> software, and provide **evidence** its modification is correct.

ForgeOS connects to Git repositories, builds repository intelligence (files +
symbols + hybrid search), plans changes, edits code through controlled tools,
runs tests in an isolated Docker sandbox, verifies the result, and produces a
human-approved commit or pull request — with the evidence attached.

## Architecture

```text
Repo → Index (FTS + tree-sitter + pgvector) → Plan → Tools → Sandbox → Verify → Approve → PR
```

See `docs/architecture/initial-architecture.md`. Key decisions in `docs/adr/`.

## Security model

- Untrusted code runs only in ephemeral sandbox containers (never the host).
- Model never sees PATs, secrets, or the Docker socket.
- Execution policies: `READ_ONLY / SAFE_EXECUTION / NETWORK_DISABLED / NETWORK_ALLOWED / PRIVILEGED` (model capped at `SAFE_EXECUTION`).
- Approval gates before code writes, risky commands, pushes, PRs. Default branch never auto-modified.

## Quickstart

```bash
cp .env.example .env        # fill LLM_API_KEY + GITHUB_PAT
docker compose -f infrastructure/compose/docker-compose.yml up -d
# API http://localhost:8000/docs   Web http://localhost:3000
make test && make lint
```

Windows notes: start Docker Desktop first; ensure `git` is on PATH
(`C:\Program Files\Git\cmd`).

## Demo

`forgeos-demo-target/` is a tiny orders service with a deterministic bug:
`POST /api/orders` fails when `discount == 100`. The flagship flow ingests the
repo, reproduces, patches, tests (expect 128/128 style report), scans, diffs,
and opens a PR after approval.

## Roadmap / Contributing

See `docs/roadmap.md`. Conventional commits (`feat/fix/refactor/test/docs/
chore/security/perf`). A feature is DONE only with impl + tests + error
handling + security note + logs + docs + green CI + a working user flow.
