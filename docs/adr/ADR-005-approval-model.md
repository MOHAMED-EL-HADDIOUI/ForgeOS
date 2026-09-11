# ADR-005 — Approval-gated external actions

Status: accepted. Date: 2026-09-11.

Context: autonomous writes/pushes/PRs are externally visible and sometimes
destructive.

Decision: hard checkpoints before (1) writing code, (2) risky commands,
(3) pushing a branch, (4) opening a PR. Workspace policy file controls
strictness; default branch is never touched automatically.

Consequences: human-in-the-loop by default; automation can relax per-policy
in Phase 3, never silently.
