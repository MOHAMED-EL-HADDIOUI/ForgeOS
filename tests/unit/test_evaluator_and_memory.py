"""Unit tests for Evaluator Benchmark Harness & Layered Memory (Sections 15 & 16)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.agent.memory import AgentMemory
from services.evaluator.harness import EvaluationHarness


def test_evaluation_harness_model_comparison(tmp_path):
    harness = EvaluationHarness(records_file=tmp_path / "eval_runs.jsonl")
    harness.record_run("task-1", "bug_fixing", "model-a", "r-1", True, 1.0, 0.0, 10, 1500, 1200)
    harness.record_run("task-2", "bug_fixing", "model-a", "r-2", True, 1.0, 0.0, 15, 1700, 1400)
    harness.record_run("task-1", "bug_fixing", "model-b", "r-3", False, 0.0, 1.0, 5, 2500, 800)

    comparison = harness.compute_model_comparison()
    assert "model-a" in comparison and "model-b" in comparison
    assert comparison["model-a"]["success_rate"] == 1.0
    assert comparison["model-b"]["success_rate"] == 0.0
    assert comparison["model-a"]["total_runs"] == 2
    assert comparison["model-a"]["avg_tokens"] == 1300


def test_layered_agent_memory():
    mem = AgentMemory()
    mem.set_short_term("current_goal", "Fix ZeroDivisionError")
    mem.set_repository_fact("entrypoint", "main.py")
    mem.record_historical_decision("orm", "SQLAlchemy 2.0", rationale="Type safety")

    assert mem.get_short_term("current_goal") == "Fix ZeroDivisionError"
    assert mem.get_repository_facts()["entrypoint"] == "main.py"
    assert len(mem.get_historical_decisions()) == 1

    prompt = mem.assemble_prompt_context()
    assert "REPOSITORY CONVENTIONS" in prompt
    assert "SQLAlchemy 2.0" in prompt
    assert "current_goal" in prompt
