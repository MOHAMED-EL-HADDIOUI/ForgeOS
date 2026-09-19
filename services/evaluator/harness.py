"""Evaluation engine & benchmark harness (Section 15).

Supports benchmark tasks:
- bug fixing
- feature implementation
- refactoring
- test generation
- security fixing

Computes metrics:
- task success rate
- test pass rate
- regression rate
- patch size (lines added/removed)
- execution latency
- token usage & estimated cost
- tool call count & iteration count
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class EvaluationMetrics:
    task_success: bool
    test_pass_rate: float
    regression_rate: float
    patch_size_lines: int
    duration_ms: int
    tokens_used: int
    estimated_cost_usd: float
    tool_calls_count: int
    iterations_count: int


@dataclass
class EvaluationRecord:
    task_id: str
    task_kind: str  # bug_fixing | feature | refactor | test_gen | security
    model: str
    run_id: str
    success: bool
    metrics: EvaluationMetrics
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BenchmarkTask:
    id: str
    name: str
    kind: str
    description: str
    repo_path: str
    test_command: str
    expected_failures_before: int = 1


class EvaluationHarness:
    """Runs evaluation benchmarks across models and produces comparison summaries."""

    def __init__(self, records_file: str | Path | None = None) -> None:
        self.records_file = Path(records_file) if records_file else None
        self.history: list[EvaluationRecord] = []

    def record_run(
        self,
        task_id: str,
        task_kind: str,
        model: str,
        run_id: str,
        success: bool,
        test_pass_rate: float,
        regression_rate: float,
        patch_size: int,
        duration_ms: int,
        tokens_used: int = 0,
        tool_calls: int = 0,
        iterations: int = 1,
    ) -> EvaluationRecord:
        # Simple token cost heuristic ($0.005 / 1k tokens)
        cost = (tokens_used / 1000.0) * 0.005
        metrics = EvaluationMetrics(
            task_success=success,
            test_pass_rate=test_pass_rate,
            regression_rate=regression_rate,
            patch_size_lines=patch_size,
            duration_ms=duration_ms,
            tokens_used=tokens_used,
            estimated_cost_usd=round(cost, 6),
            tool_calls_count=tool_calls,
            iterations_count=iterations,
        )
        rec = EvaluationRecord(
            task_id=task_id,
            task_kind=task_kind,
            model=model,
            run_id=run_id,
            success=success,
            metrics=metrics,
        )
        self.history.append(rec)
        if self.records_file:
            try:
                self.records_file.parent.mkdir(parents=True, exist_ok=True)
                with open(self.records_file, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec.to_dict()) + "\n")
            except Exception:
                pass
        return rec

    def compute_model_comparison(self) -> dict[str, dict[str, Any]]:
        """Aggregates metrics by model to compare performance."""
        by_model: dict[str, list[EvaluationRecord]] = {}
        for r in self.history:
            by_model.setdefault(r.model, []).append(r)

        summary = {}
        for model, recs in by_model.items():
            total = len(recs)
            successes = sum(1 for r in recs if r.success)
            avg_pass_rate = sum(r.metrics.test_pass_rate for r in recs) / total
            avg_latency = sum(r.metrics.duration_ms for r in recs) / total
            avg_tokens = sum(r.metrics.tokens_used for r in recs) / total
            total_cost = sum(r.metrics.estimated_cost_usd for r in recs)
            summary[model] = {
                "total_runs": total,
                "success_rate": round(successes / total, 3),
                "avg_test_pass_rate": round(avg_pass_rate, 3),
                "avg_latency_ms": int(avg_latency),
                "avg_tokens": int(avg_tokens),
                "total_cost_usd": round(total_cost, 4),
            }
        return summary


def record_evaluation(rec: EvaluationRecord) -> EvaluationRecord:
    return rec
