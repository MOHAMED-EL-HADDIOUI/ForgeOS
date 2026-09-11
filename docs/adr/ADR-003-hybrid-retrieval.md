# ADR-003 — Hybrid code retrieval

Status: accepted. Date: 2026-09-11.

Context: embeddings alone are a poor model of code structure.

Decision: fuse lexical (FTS) + AST/symbol (tree-sitter) + vector (pgvector)
with reciprocal-rank fusion. Git history and docs join in Phase 2.

Consequences: better grounding for the planner; no whole-repo-to-LLM.
