# ForgeOS — Initial Architecture (M1)

Status: accepted. Date: 2026-09-11.

## 1. Principle

AI must understand software, modify it, and provide **evidence** the change is
correct. Every code change ships with: what changed, why, what was tested,
pass/fail, remaining risks, affected files, assumptions.

## 2. Topology (M1)

```text
Next.js web (apps/web)
   │ REST /api/v1 + SSE run events
FastAPI api (apps/api)
   ├── routes: repositories, tasks, runs, executions, pull-requests
   ├── Celery dispatch (index / execute / verify jobs) — never inline in HTTP
   └── Postgres (domain + FTS + pgvector) / Redis (broker + result)
Celery worker
   ├── services/github   → GitHub PAT client
   ├── services/indexer  → clone → files → tree-sitter symbols → embeddings
   ├── services/agent    → ModelProvider → Planner → Coding (tools only)
   └── services/executor → sandbox manager → ephemeral container → verify
```

Why this shape (Rules 7/8): one deployable API + one worker pool, not a
microservice fan-out. `services/` are importable packages with explicit
interfaces, so Phase 2/3 can extract them without rewriting callers.

## 3. Request flow (happy path)

```text
POST /repositories {clone_url} → clone (server-side PAT) → snapshot
POST /{id}/index → celery index job → files + symbols + vectors
POST /tasks {repo_id, description} → task row
POST /tasks/{id}/run → run row → planner (LLM, structured JSON)
   → approval gate (before code write) → coding agent (tool calls persisted)
   → executor: spawn sandbox → install → tests/lint → destroy
   → verification report → approval gate → push branch + open PR
GET /runs/{id}/events (SSE) streams every step for the Run page.
```

## 4. Agent layer

`ModelProvider` (OpenAI-compatible base URL/key/model) → `LLMClient`
(retries, timeouts, token accounting) → `Agent` subclasses
(`PlannerAgent`, `CodingAgent`). All repo/host access goes through the typed
`Tool` interface; every invocation is persisted as a `tool_calls` row with
timing and output summary. The model never sees PATs, secrets, or the Docker
socket — only the sandbox manager (server code) does.

## 5. Retrieval (hybrid, no whole-repo-to-LLM)

Postgres FTS (lexical) + `symbols` table (tree-sitter AST) + pgvector
(embeddings), fused with reciprocal-rank fusion. Context builder pulls
top-k files/symbols per planner step. Graph tables (`dependencies`) are
skeletal in M1; full call-graph traversal is Phase 2.

## 6. Sandbox & safety

Per-execution ephemeral container (`forgeos/sandbox-runner`), default policy
`SAFE_EXECUTION` + `NETWORK_DISABLED`, timeout + CPU/mem/process caps,
secret filtering, log capture. Policies `READ_ONLY / SAFE_EXECUTION /
NETWORK_DISABLED / NETWORK_ALLOWED / PRIVILEGED` exist in config; model can
only ever request up to `SAFE_EXECUTION`. `PRIVILEGED` requires workspace
policy + human approval and is never default. Default branch is never
modified automatically.

## 7. Verification

`format → lint → unit → typecheck → regression → review-stub`. Status
`verified` is written only when every gate actually executed and passed —
never inferred. Report shape follows the Master Prompt §14 JSON.

## 8. What M1 deliberately omits

GitHub OAuth/App, Review/Security/Doc agents, eval dashboard, OTel export,
org/SSO support, SDK/CLI. Each has a stub directory + ADR slot so Phase 2/3
plugs in without core rewrites. See `docs/roadmap.md` and `docs/adr/`.
