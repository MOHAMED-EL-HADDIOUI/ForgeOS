"""Evaluation harness stub (Phase 2 owns the dashboard).

M1 responsibility: record every run reproducibly so later metrics
(task success, pass rate, cost, latency, regressions) can be computed.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EvaluationRecord:
    task_kind: str  # bug_fix | feature | refactor | test_gen | security | docs | perf
    run_id: str
    success: bool
    tests_passed: int = 0
    tests_failed: int = 0
    tokens_used: int = 0
    cost_usd: float = 0.0
    duration_ms: int = 0


def record_evaluation(rec: EvaluationRecord) -> EvaluationRecord:
    # Phase 2 persists to evaluation_runs + serves the dashboard. M1 returns
    # the record so the run pipeline already emits the right shape.
    return rec
