# ADR-004 — Explicit agent orchestration layer

Status: accepted. Date: 2026-09-11.

Context: LLM calls scattered through route handlers become untestable.

Decision: all model access flows through `ModelProvider → LLMClient → Agent`
in `services/agent`, behind the typed `Tool` interface. M1 ships Planner +
Coding; Review/Security/Doc agents plug into the same base in Phase 2.

Consequences: token/latency/cost accounting in one place; provider swap is
config-only (any OpenAI-compatible endpoint).
