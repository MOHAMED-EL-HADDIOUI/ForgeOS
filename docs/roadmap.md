# ForgeOS Roadmap

## M1 — Verified vertical slice
- [x] Monorepo shape + compose (postgres/pgvector, redis, api, worker, web)
- [x] FastAPI skeleton + versioned API + SSE run events
- [x] GitHub PAT client (clone, branch, push, PR)
- [x] Indexer: files + tree-sitter symbols (Python, TS/JS) + pgvector
- [x] Planner + Coding agents over typed tools
- [x] Docker sandbox + verification pipeline + approval gates
- [x] M1 web pages + flagship demo block
- [x] `forgeos-demo-target` deterministic bug (discount == 100%)
- [x] Live end-to-end verified proof run

## Phase 2 — Advanced Platform Architecture & Code Intelligence
- [x] Architecture/dependency graph + call-graph traversal (Python AST, TS/JS, Go, Rust, React Flow export)
- [x] Specialized Agents: Repository Analyst, Review Agent, Security Agent, Test Agent, Documentation Agent
- [x] Full 9-Gate Verification Engine (formatting, lint, unit, integration, typecheck, static, security, regression, review)
- [x] Expanded Typed Tool System (`patch_file`, `search_code`, `run_security_scan`, `inspect_dependencies`, etc.)
- [x] Evaluation framework + model-comparison dashboard (metrics: success rate, pass rate, latency, token cost)
- [x] Layered Agent Memory (short-term, run, repository facts, historical decisions)
- [x] Prometheus & OpenTelemetry telemetry exporter (`/metrics`)
- [x] Python SDK (`ForgeOS`) + Developer CLI (`forge analyze/verify/task/run`)
- [x] Web frontend tabs (Overview, Architecture, Code, Dependencies, Security, Tests) + Evaluations & Settings pages
- [x] Dual-mode execution sandbox (Docker + safe isolated host runner fallback)

## Phase 3 — Enterprise Collaboration & Autonomous Workflows
- [ ] Autonomous issue resolution + benchmark datasets
- [ ] Multi-agent workflows, team/org support, policy engine
- [ ] GitHub App / OAuth, advanced automation, remote executors
- [ ] Enterprise SSO, advanced audit logs
