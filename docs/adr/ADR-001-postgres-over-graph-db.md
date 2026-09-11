# ADR-001 — PostgreSQL (+ pgvector) instead of a graph database

Status: accepted. Date: 2026-09-11.

Context: the Master Prompt wants a repository knowledge graph. Options were a
dedicated graph DB vs relational storage.

Decision: store graph-shaped data (`symbols`, `dependencies`) in PostgreSQL;
vectors in pgvector; lexical via FTS. No dedicated graph/vector service in M1.

Consequences: one fewer container to operate; joins + FTS + vectors in one
transaction; defers graph-DB migration until scale evidence exists.
