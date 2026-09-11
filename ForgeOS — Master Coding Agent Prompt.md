# FORGEOS
## AI Software Engineering Platform

You are the lead architect, senior AI engineer, staff software engineer, security engineer, DevOps engineer, QA engineer, and product designer responsible for building **ForgeOS**.

ForgeOS is an **AI-native software engineering platform** that connects to Git repositories, understands a codebase, investigates issues, plans changes, edits code, runs tests, evaluates the result, and produces a verified engineering artifact such as a commit or pull request.

This is NOT a chatbot.

This is NOT another generic RAG demo.

This is NOT a toy autonomous coding agent.

ForgeOS must be designed as a serious, extensible engineering platform with strong isolation, observability, evaluation, reproducibility, and human control.

---

# 1. PRODUCT VISION

Build a system around this principle:

> **AI should not merely generate code. AI should understand software, modify software, and provide evidence that its modification is correct.**

The fundamental workflow is:

```text
Repository
    ↓
Ingestion
    ↓
Repository Intelligence
    ↓
Architecture / Dependency Graph
    ↓
Issue / Task Understanding
    ↓
Planning
    ↓
Agent Execution
    ↓
Code Changes
    ↓
Sandbox Execution
    ↓
Tests / Lint / Static Analysis / Security
    ↓
Evaluation
    ↓
Human Review
    ↓
Verified Commit / Pull Request
```

Every agent action must be observable and auditable.

Every generated code change should have evidence attached to it.

---

# 2. TARGET USERS

Primary:

- software engineers
- AI engineers
- platform engineers
- engineering teams
- open-source maintainers

Secondary:

- researchers working on coding agents
- developer productivity teams
- security engineering teams
- technical leads

The platform should eventually support:

```text
Solo developer
→ Small team
→ Open-source project
→ Enterprise engineering team
```

---

# 3. CORE DIFFERENTIATOR

The central differentiator is:

# VERIFIED ENGINEERING

ForgeOS must avoid the pattern:

```text
User asks
→ LLM generates code
→ Done
```

Instead:

```text
Task
 ↓
Understand repository
 ↓
Generate plan
 ↓
Identify relevant files
 ↓
Create tests / reproduction
 ↓
Implement change
 ↓
Run verification
 ↓
Analyze failures
 ↓
Iterate
 ↓
Security + static analysis
 ↓
Behavioral evaluation
 ↓
Generate evidence
 ↓
Human approval
 ↓
Commit / PR
```

The agent is not considered successful because it produced code.

It is successful because the system can demonstrate:

- what changed
- why it changed
- what was tested
- what passed
- what failed
- what risks remain
- what files were affected
- what assumptions were made

---

# 4. TECH STACK

Use a modern production-oriented stack.

## Frontend

Use:

- Next.js 16+
- TypeScript
- React
- Tailwind CSS
- shadcn/ui
- Radix UI where appropriate
- TanStack Query
- Zustand only where client state is necessary
- React Flow for architecture/dependency visualization
- Monaco Editor
- Recharts or ECharts for analytics
- Framer Motion for restrained animation

Design philosophy:

- premium
- technical
- minimal
- dark-first
- excellent typography
- dense but readable
- professional developer-tool aesthetic
- avoid generic SaaS templates

The product should visually feel closer to:

```text
GitHub
+
Linear
+
Vercel
+
Cursor
+
Datadog
```

rather than a typical AI chatbot.

---

# 5. BACKEND

Use:

- Python 3.12+
- FastAPI
- Pydantic v2
- SQLAlchemy 2
- Alembic
- PostgreSQL
- Redis
- Celery OR a modern async worker architecture

Prefer an event-driven architecture where appropriate.

Use:

- REST API for public application operations
- WebSocket or Server-Sent Events for streaming agent activity
- background workers for repository indexing, execution and evaluation

Do NOT put long-running agent execution inside synchronous HTTP requests.

---

# 6. AI / AGENT LAYER

Build an explicit agent orchestration layer.

Do not scatter LLM calls throughout the application.

Create abstractions such as:

```python
ModelProvider
LLMClient
Agent
Tool
Task
Run
Execution
Evaluation
```

Support OpenAI-compatible APIs.

The architecture must allow:

- OpenAI
- Anthropic
- Gemini
- local models through Ollama
- local OpenAI-compatible servers
- other OpenAI-compatible gateways

The model provider must be configurable.

---

# 7. AGENT ARCHITECTURE

Implement specialized agents.

## Planner Agent

Responsibilities:

- understand user task
- inspect repository context
- identify relevant files
- formulate implementation strategy
- identify risks
- define verification requirements

Output structured JSON:

```json
{
  "goal": "...",
  "assumptions": [],
  "affected_files": [],
  "steps": [],
  "tests_required": [],
  "risks": [],
  "verification_plan": []
}
```

---

## Repository Analyst Agent

Responsibilities:

- understand architecture
- identify frameworks
- identify entry points
- detect service boundaries
- map dependencies
- identify test structure
- identify configuration
- identify CI/CD
- identify database integration

Produce:

```text
Repository Profile
Architecture Graph
Technology Graph
Dependency Graph
Test Map
Risk Map
```

---

## Coding Agent

Responsibilities:

- modify files
- create files
- refactor code
- implement features
- preserve project conventions

The coding agent must NOT directly have unrestricted access to the host system.

All dangerous actions must go through controlled tools.

---

## Test Agent

Responsibilities:

- reproduce bugs
- add regression tests
- run existing tests
- create missing tests
- analyze failing tests

---

## Review Agent

Responsibilities:

- inspect diff
- detect bugs
- detect regressions
- detect unnecessary complexity
- evaluate maintainability

---

## Security Agent

Responsibilities:

- dependency vulnerabilities
- secrets
- dangerous patterns
- injection risks
- unsafe shell execution
- insecure configuration
- authentication/authorization mistakes

Use established tools where available instead of asking an LLM to pretend it is a scanner.

---

## Documentation Agent

Responsibilities:

- update README
- update architecture docs
- update changelog
- generate implementation notes

---

# 8. TOOL SYSTEM

Create an explicit typed tool interface.

Example:

```text
list_repository_files()
read_file()
search_code()
search_text()
inspect_symbols()
get_git_status()
get_git_diff()
get_commit()
get_issue()
get_pull_request()
create_branch()
write_file()
patch_file()
delete_file()
run_command()
run_tests()
run_linter()
run_formatter()
run_security_scan()
inspect_logs()
inspect_process()
inspect_dependencies()
```

Every tool invocation must have:

```json
{
  "tool": "...",
  "arguments": {},
  "started_at": "...",
  "finished_at": "...",
  "duration_ms": 0,
  "success": true,
  "output_summary": "...",
  "error": null
}
```

Persist tool events.

---

# 9. GIT / GITHUB INTEGRATION

GitHub must be a first-class integration.

Support:

- OAuth / GitHub App authentication
- repository selection
- branches
- issues
- pull requests
- commits
- file browsing
- PR creation
- PR diff
- PR comments
- CI status

ForgeOS should be able to execute:

```text
Issue
 ↓
Analyze
 ↓
Plan
 ↓
Create branch
 ↓
Modify repository
 ↓
Run tests
 ↓
Create commit
 ↓
Push branch
 ↓
Create Pull Request
```

Never modify the default branch automatically.

Require explicit approval for destructive or externally visible operations.

---

# 10. CODE INTELLIGENCE

This is a major subsystem.

Use:

- Tree-sitter
- language-specific parsers
- AST analysis
- symbol extraction
- import analysis
- call relationships where possible
- dependency analysis

Initial language support:

1. Python
2. TypeScript
3. JavaScript
4. Java
5. Go
6. Rust

Architecture should allow adding:

- C#
- Kotlin
- C++
- PHP
- Ruby
- C

The system must not rely purely on embeddings to understand source code.

Use multiple representations:

```text
Raw source
+
AST
+
Symbols
+
Imports
+
Call/dependency relations
+
Git history
+
Documentation
+
Embeddings
```

---

# 11. REPOSITORY KNOWLEDGE GRAPH

Create a repository graph.

Entities:

```text
Repository
File
Directory
Module
Class
Function
Method
Interface
Endpoint
Database
Table
Service
Dependency
Test
Issue
PR
Commit
```

Relations:

```text
imports
calls
extends
implements
contains
tested_by
modified_by
depends_on
documented_by
introduced_by
```

Store graph data in PostgreSQL initially.

Do not introduce a dedicated graph database unless justified by actual scale.

---

# 12. SEARCH / RETRIEVAL

Use hybrid retrieval.

Combine:

```text
Lexical search
+
AST/symbol search
+
Vector similarity
+
Graph traversal
+
Git history
```

Recommended:

- PostgreSQL full-text search initially
- pgvector OR Qdrant for embeddings
- BM25-compatible lexical ranking
- reciprocal rank fusion / hybrid ranking

Do not blindly send entire repositories to an LLM.

Build context dynamically.

---

# 13. EXECUTION SANDBOX

This is one of the most important components.

Agent-generated code must run in an isolated environment.

Preferred architecture:

```text
ForgeOS worker
      ↓
Sandbox manager
      ↓
Ephemeral Docker container
      ↓
Repository checkout
      ↓
Dependency installation
      ↓
Tests / lint / scans
      ↓
Results
      ↓
Container destroyed
```

Never execute arbitrary generated commands directly on the host.

Implement:

- timeout
- CPU limit
- memory limit
- process limit
- filesystem isolation
- network policy
- environment-variable filtering
- secret isolation
- execution logs

Have explicit policies:

```text
READ_ONLY
SAFE_EXECUTION
NETWORK_DISABLED
NETWORK_ALLOWED
PRIVILEGED
```

Never expose privileged execution to the model by default.

---

# 14. VERIFICATION ENGINE

Create a dedicated verification service.

Pipeline:

```text
Formatting
    ↓
Lint
    ↓
Unit Tests
    ↓
Integration Tests
    ↓
Type Checking
    ↓
Static Analysis
    ↓
Security Scan
    ↓
Regression Tests
    ↓
Agent Review
```

Produce:

```json
{
  "status": "verified",
  "checks": [],
  "tests_passed": 128,
  "tests_failed": 0,
  "security_findings": 0,
  "lint_errors": 0,
  "duration_ms": 84231
}
```

Never label a change "verified" unless defined verification gates have actually passed.

---

# 15. EVALUATION ENGINE

ForgeOS itself must have an evaluation framework.

Support benchmark tasks:

```text
bug fixing
feature implementation
refactoring
test generation
security fixing
documentation updates
performance optimization
```

Metrics:

```text
task success
test pass rate
regression rate
patch size
execution time
token usage
cost
tool calls
iteration count
human acceptance
```

Store every run reproducibly.

Build a dashboard:

```text
Model
Agent strategy
Repository
Task
Success rate
Average cost
Average latency
Regression rate
```

This is a crucial differentiator.

---

# 16. AGENT MEMORY

Implement layered memory:

### Short-term

Current task context.

### Run memory

Everything related to the current execution.

### Repository memory

Stable architecture information.

### Historical memory

Previous bugs, decisions and accepted/rejected approaches.

Do not automatically store everything.

Add explicit memory policies.

---

# 17. HUMAN-IN-THE-LOOP

The user must be able to inspect:

```text
Plan
Reasoning summary
Tool calls
Files changed
Diff
Test results
Security results
Evaluation
```

before approving external actions.

Approval checkpoints:

```text
Before writing code
Before executing risky command
Before pushing branch
Before creating PR
```

Allow workspace-level policies to control this.

---

# 18. SAFETY

Implement defense-in-depth.

Never expose:

- host secrets
- SSH keys
- GitHub tokens
- API keys
- arbitrary filesystem access

to the model unless explicitly mediated.

Secrets must be injected only into the appropriate execution environment.

Add:

- command allow/deny policies
- path restrictions
- network policy
- secret scanning
- prompt injection detection
- untrusted repository detection
- malicious build-script awareness

Treat repository contents as potentially hostile.

---

# 19. OBSERVABILITY

Use OpenTelemetry.

Track:

```text
agent runs
LLM calls
tokens
latency
tool execution
sandbox execution
database operations
errors
verification
```

Expose:

- structured logs
- traces
- metrics

Prometheus-compatible metrics.

Grafana-compatible dashboards.

Useful metrics:

```text
forge_agent_runs_total
forge_agent_run_duration_seconds
forge_llm_requests_total
forge_llm_tokens_total
forge_tool_calls_total
forge_verification_failures_total
forge_sandbox_execution_seconds
forge_tasks_success_total
```

---

# 20. DATABASE MODEL

Create migrations for at least:

```text
users
organizations
repositories
repository_snapshots
repository_files
symbols
dependencies
issues
pull_requests
commits
tasks
runs
agent_steps
tool_calls
model_calls
artifacts
executions
verification_runs
verification_checks
evaluation_tasks
evaluation_runs
memories
approvals
audit_logs
api_keys
```

Use UUIDs.

Use timestamps everywhere.

Use soft deletion where appropriate.

Maintain strong foreign keys.

---

# 21. API DESIGN

Use versioned APIs:

```text
/api/v1/
```

Example:

```text
GET    /repositories
POST   /repositories
GET    /repositories/{id}
POST   /repositories/{id}/index
GET    /repositories/{id}/architecture
GET    /repositories/{id}/files
GET    /repositories/{id}/graph

POST   /tasks
GET    /tasks/{id}
POST   /tasks/{id}/run

GET    /runs/{id}
GET    /runs/{id}/events
POST   /runs/{id}/approve

GET    /executions/{id}
GET    /executions/{id}/logs

GET    /evaluations
POST   /evaluations

GET    /pull-requests
POST   /pull-requests
```

Generate OpenAPI documentation automatically.

---

# 22. FRONTEND PAGES

Build:

## Dashboard

Shows:

- active runs
- repositories
- recent tasks
- verification status
- token usage
- cost
- failures

## Repository page

Tabs:

```text
Overview
Architecture
Code
Issues
PRs
Commits
Dependencies
Security
Tests
Agent Runs
```

## Task page

Show:

```text
Task description

Plan
  ↓
Agent activity
  ↓
Tool calls
  ↓
Files changed
  ↓
Diff
  ↓
Tests
  ↓
Security
  ↓
Verification
```

## Architecture page

Interactive graph.

## Run page

Real-time event stream.

## Evaluation page

Benchmark and model comparison.

## Settings

- providers
- GitHub
- sandbox policies
- model routing
- security
- workspace
- notifications

---

# 23. MONACO CODE EXPERIENCE

Integrate Monaco Editor.

Features:

- syntax highlighting
- diff view
- file tree
- inline diagnostics
- changed-line indicators
- search
- symbol navigation

Eventually support agent edits visualized inline.

---

# 24. DESIGN SYSTEM

Visual identity:

Name: ForgeOS

Concept:

```text
Forge
=
build
shape
strength
engineering
```

Use a sophisticated technical visual identity.

Avoid cliché AI visuals.

Do NOT use:

- giant robot graphics
- generic glowing brains
- excessive gradients
- excessive glassmorphism
- cartoon AI assistants

Prefer:

- dark graphite
- subtle accent color
- crisp cards
- technical data visualization
- monospace metadata
- excellent spacing
- thin borders
- purposeful animation

The product should look credible to a staff engineer.

---

# 25. MONOREPO

Use:

```text
forgeos/
├── apps/
│   ├── web/
│   └── api/
│
├── services/
│   ├── agent/
│   ├── indexer/
│   ├── executor/
│   ├── evaluator/
│   └── github/
│
├── packages/
│   ├── types/
│   ├── config/
│   └── sdk/
│
├── infrastructure/
│   ├── docker/
│   ├── compose/
│   ├── prometheus/
│   └── grafana/
│
├── docs/
│   ├── architecture/
│   ├── adr/
│   ├── security/
│   └── development/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── evaluations/
│
└── README.md
```

Use a coherent package/build strategy.

---

# 26. DEVELOPMENT ENVIRONMENT

Provide:

```bash
docker compose up -d
```

to start:

```text
PostgreSQL
Redis
Qdrant
API
Workers
Frontend
```

Everything should have health checks.

Provide:

```bash
make dev
make test
make lint
make format
make typecheck
make security
make e2e
make eval
make build
```

Use `.env.example`.

Never commit real credentials.

---

# 27. TESTING STRATEGY

Target:

### Backend

- pytest
- unit
- integration

### Frontend

- Vitest
- React Testing Library

### E2E

- Playwright

### Agent evaluation

Custom evaluation harness.

### Security

- Bandit
- Semgrep
- dependency scanning
- secret scanning

### Code quality

- Ruff
- mypy or pyright
- ESLint
- Prettier

For each meaningful feature, write tests.

Do not fabricate test counts or quality claims.

---

# 28. CI/CD

Create GitHub Actions workflows:

```text
lint.yml
test.yml
security.yml
e2e.yml
build.yml
```

PR pipeline:

```text
install
→ lint
→ typecheck
→ unit tests
→ integration tests
→ security scan
→ build
```

Use caching correctly.

Build Docker images.

Publish artifacts where appropriate.

---

# 29. DOCUMENTATION

The README must explain:

1. What ForgeOS is
2. Why it exists
3. Architecture
4. Security model
5. Agent architecture
6. Sandbox architecture
7. Evaluation system
8. Development setup
9. Demo
10. Roadmap
11. Contributing

Create Architecture Decision Records.

Examples:

```text
ADR-001 PostgreSQL over graph database
ADR-002 Docker sandbox model
ADR-003 hybrid code retrieval
ADR-004 agent orchestration
ADR-005 approval model
ADR-006 provider abstraction
```

---

# 30. MVP

Do NOT attempt everything simultaneously.

Phase 1 must deliver a compelling vertical slice.

MVP:

```text
GitHub OAuth
      ↓
Repository selection
      ↓
Repository indexing
      ↓
Code search
      ↓
Task creation
      ↓
Planner agent
      ↓
Coding agent
      ↓
Docker sandbox
      ↓
Tests
      ↓
Diff
      ↓
Human approval
      ↓
Commit / PR
```

A user should be able to connect a GitHub repository and ask:

> "Fix this bug."

ForgeOS must be capable of producing an actual tested patch.

That is the MVP.

---

# 31. PHASE 2

Add:

- architecture graph
- dependency graph
- code intelligence
- security agent
- review agent
- evaluation framework
- repository memory
- OpenTelemetry
- analytics
- model comparison

---

# 32. PHASE 3

Add:

- autonomous issue resolution
- benchmark datasets
- multi-agent workflows
- team collaboration
- organization support
- policy engine
- advanced GitHub automation
- remote execution workers
- enterprise SSO
- advanced audit logs

---

# 33. IMPORTANT ENGINEERING RULES

Follow these rules throughout development.

### Rule 1

Do not create fake functionality.

If something is not implemented, say so.

### Rule 2

Do not hardcode model responses.

### Rule 3

Do not fake execution results.

### Rule 4

Do not claim tests passed unless they actually ran.

### Rule 5

Do not execute untrusted code on the host.

### Rule 6

Do not store credentials in source code.

### Rule 7

Do not create unnecessary microservices.

Use services only when there is a real architectural reason.

### Rule 8

Prefer simple working architecture over premature complexity.

### Rule 9

Every important architectural decision should have documentation.

### Rule 10

Every major feature needs tests.

### Rule 11

Every dangerous operation requires explicit policy/approval.

### Rule 12

The platform must remain usable even when the LLM provider is unavailable.

---

# 34. PRODUCT QUALITY BAR

ForgeOS should feel like a real engineering product.

Every screen should answer:

```text
What is happening?
Why is it happening?
What changed?
Is it correct?
What should I do next?
```

Avoid noisy dashboards.

Avoid artificial AI animations.

Avoid fake metrics.

Prefer evidence.

---

# 35. FIRST DEMO SCENARIO

Create a deterministic demo repository specifically for ForgeOS.

Example:

```text
forgeos-demo-target/
```

The repository intentionally contains a bug.

Example:

```text
POST /api/orders
```

fails under a particular edge case.

ForgeOS should:

```text
1. ingest repository
2. understand architecture
3. inspect issue
4. locate relevant code
5. generate reproduction
6. create regression test
7. implement fix
8. run tests
9. run security checks
10. display diff
11. request approval
12. create commit
13. generate verification report
```

The entire flow must be reproducible.

This demo is extremely important.

---

# 36. FLAGSHIP DEMO EXPERIENCE

The landing page should have a strong interactive demonstration.

Example:

```text
Issue #142
"Orders fail when discount is exactly 100%"

[Analyze]

Repository understanding      ✓
Relevant files                ✓
Root cause identified         ✓
Regression test created       ✓
Patch generated               ✓
Tests                         128 / 128 ✓
Security scan                 0 findings ✓
Review                        PASS ✓

[View Diff]    [Approve & Create PR]
```

This communicates the product better than a generic chat interface.

---

# 37. DOGFOODING

ForgeOS should eventually analyze its own repository.

Once MVP works:

```text
ForgeOS → analyzes ForgeOS
ForgeOS → opens issue
ForgeOS → fixes issue
ForgeOS → verifies patch
ForgeOS → opens PR
```

This creates a powerful demonstration of the system's purpose.

---

# 38. CONNECTION TO MY EXISTING PROJECT ECOSYSTEM

Design ForgeOS so it can eventually integrate with existing AI engineering tools.

Potential integrations:

```text
Hydra
CacheMind
BugLens
EvalForge
QueryGate
SourceLock
Vigilon
Kairos-AI
```

Do not tightly couple the codebase to them.

Use provider/plugin interfaces.

Possible adapters:

```text
LLM Gateway Adapter
Code Analysis Adapter
Security Adapter
Evaluation Adapter
Observability Adapter
```

The architecture should make this possible without rewriting the core.

---

# 39. API / SDK

Create a ForgeOS SDK eventually.

Example:

```python
from forgeos import ForgeOS

forge = ForgeOS(base_url="http://localhost:8000")

task = forge.tasks.create(
    repository="owner/repository",
    description="Fix the failing payment test"
)

run = forge.tasks.run(task.id)

print(run.status)
```

Also consider a CLI:

```bash
forge login

forge repo add owner/repository

forge analyze

forge task "Fix the authentication regression"

forge run

forge verify

forge pr
```

The CLI can become an important developer experience.

---

# 40. INITIAL IMPLEMENTATION ORDER

Implement in exactly this general order:

### Step 1
Create monorepo.

### Step 2
Set up PostgreSQL + Redis.

### Step 3
Implement FastAPI skeleton.

### Step 4
Implement authentication.

### Step 5
Implement GitHub integration.

### Step 6
Implement repository cloning/import.

### Step 7
Implement repository file indexing.

### Step 8
Implement Tree-sitter code intelligence.

### Step 9
Implement hybrid search.

### Step 10
Implement task model.

### Step 11
Implement planner agent.

### Step 12
Implement coding agent.

### Step 13
Implement Docker sandbox.

### Step 14
Implement test runner.

### Step 15
Implement verification engine.

### Step 16
Implement diff viewer.

### Step 17
Implement approval workflow.

### Step 18
Implement GitHub PR creation.

### Step 19
Implement real-time run events.

### Step 20
Build polished frontend.

### Step 21
Add evaluation harness.

### Step 22
Add observability.

### Step 23
Add documentation.

### Step 24
Create deterministic demo repository.

---

# 41. CODING STYLE

Use:

- strict typing
- small modules
- explicit interfaces
- dependency injection where useful
- clear error handling
- structured logging
- configuration via environment
- deterministic tests
- meaningful comments only
- no unnecessary abstractions

Keep domain logic independent from infrastructure where possible.

---

# 42. GIT WORKFLOW

Use conventional commits:

```text
feat:
fix:
refactor:
test:
docs:
chore:
security:
perf:
```

Never make giant commits.

Prefer small logical commits.

Create branches for significant features.

Use PRs for major changes.

---

# 43. DEFINITION OF DONE

A feature is DONE only when:

```text
Implementation exists
+
Tests exist
+
Errors handled
+
Security considered
+
Logging exists
+
Documentation updated
+
CI passes
+
User workflow works
```

Do not stop merely because the code compiles.

---

# 44. YOUR ROLE AS CODING AGENT

Act proactively.

Do not repeatedly ask for permission for routine engineering decisions.

Make reasonable technical decisions.

When there are multiple valid approaches:

1. choose the simplest production-appropriate approach
2. document the decision
3. continue implementation

Ask the user only when a decision fundamentally changes product scope, security, or irreversible external behavior.

Before implementing major architecture, inspect the existing project state.

Never assume files exist.

Never overwrite meaningful work without inspecting it first.

---

# 45. FIRST TASK

Before writing substantial code:

1. Inspect the current working directory.
2. Determine whether a ForgeOS repository already exists.
3. Inspect the current environment.
4. Check installed runtimes.
5. Check Docker availability.
6. Check Git availability.
7. Check Node/Python versions.
8. Check available local services.
9. If the directory is empty, scaffold the repository.
10. Produce a concise architecture plan in `docs/architecture/initial-architecture.md`.
11. Produce `docs/roadmap.md`.
12. Produce `README.md`.
13. Then implement the MVP vertically from GitHub repository connection through verified PR creation.

Do NOT spend the entire first phase creating documentation without functionality.

The priority is:

# BUILD A WORKING END-TO-END VERTICAL SLICE.

At the end of the first milestone, I want to be able to demonstrate:

```text
GitHub repository
      ↓
ForgeOS
      ↓
Analyze issue
      ↓
Plan
      ↓
Modify code
      ↓
Run tests in sandbox
      ↓
Review diff
      ↓
Approve
      ↓
Create PR
```

That flow is the heart of ForgeOS.

Build it exceptionally well.