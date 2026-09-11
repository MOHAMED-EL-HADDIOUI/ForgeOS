# ForgeOS Roadmap

## M1 — Verified vertical slice (current)
- [x] Monorepo shape + compose (postgres/pgvector, redis, api, worker, web)
- [x] FastAPI skeleton + versioned API + SSE run events
- [x] GitHub PAT client (clone, branch, push, PR)
- [x] Indexer: files + tree-sitter symbols (Python, TS/JS) + pgvector
- [x] Planner + Coding agents over typed tools
- [x] Docker sandbox + verification pipeline + approval gates
- [x] M1 web pages + flagship demo block
- [x] `forgeos-demo-target` deterministic bug (discount == 100%)
- [ ] Live end-to-end proof run (needs Docker daemon + LLM key)

## Phase 2
- Architecture/dependency graph + call-graph traversal
- Review agent, Security agent (real scanners: Bandit/Semgrep/dep audit), Doc agent
- Evaluation framework + model-comparison dashboard
- Repository memory + historical memory policies
- OpenTelemetry export + Prometheus/Grafana dashboards
- Settings pages (providers, policies, GitHub App)

## Phase 3
- Autonomous issue resolution + benchmark datasets
- Multi-agent workflows, team/org support, policy engine
- GitHub App / OAuth, advanced automation, remote executors
- Enterprise SSO, advanced audit logs
- SDK + CLI (`forge login/repo/task/run/verify/pr`)
