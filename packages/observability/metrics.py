"""Observability & Prometheus metrics exporter (Section 19).

Exports:
- forge_agent_runs_total
- forge_agent_run_duration_seconds
- forge_llm_requests_total
- forge_llm_tokens_total
- forge_tool_calls_total
- forge_verification_failures_total
- forge_sandbox_execution_seconds
- forge_tasks_success_total
"""

from __future__ import annotations

from collections import defaultdict


class MetricsRegistry:
    def __init__(self) -> None:
        self.agent_runs_total: dict[str, int] = defaultdict(int)  # status -> count
        self.agent_run_durations: list[float] = []
        self.llm_requests_total: dict[str, int] = defaultdict(int)  # model -> count
        self.llm_tokens_total: dict[str, int] = defaultdict(int)  # type (prompt/completion) -> count
        self.tool_calls_total: dict[str, int] = defaultdict(int)  # tool -> count
        self.verification_failures_total = 0
        self.sandbox_execution_seconds: list[float] = []
        self.tasks_success_total = 0

    def record_agent_run(self, status: str, duration_s: float) -> None:
        self.agent_runs_total[status] += 1
        self.agent_run_durations.append(duration_s)
        if status == "verified":
            self.tasks_success_total += 1

    def record_llm_call(self, model: str, prompt_tokens: int, completion_tokens: int) -> None:
        self.llm_requests_total[model] += 1
        self.llm_tokens_total["prompt"] += prompt_tokens
        self.llm_tokens_total["completion"] += completion_tokens

    def record_tool_call(self, tool: str) -> None:
        self.tool_calls_total[tool] += 1

    def record_verification_failure(self) -> None:
        self.verification_failures_total += 1

    def record_sandbox_run(self, duration_s: float) -> None:
        self.sandbox_execution_seconds.append(duration_s)

    def render_prometheus(self) -> str:
        lines = []
        # agent runs
        lines.append("# HELP forge_agent_runs_total Total agent runs by status")
        lines.append("# TYPE forge_agent_runs_total counter")
        for status, count in self.agent_runs_total.items():
            lines.append(f'forge_agent_runs_total{{status="{status}"}} {count}')
        if not self.agent_runs_total:
            lines.append('forge_agent_runs_total{status="idle"} 0')

        # tasks success
        lines.append("# HELP forge_tasks_success_total Total successful verified tasks")
        lines.append("# TYPE forge_tasks_success_total counter")
        lines.append(f"forge_tasks_success_total {self.tasks_success_total}")

        # llm requests
        lines.append("# HELP forge_llm_requests_total Total LLM API requests")
        lines.append("# TYPE forge_llm_requests_total counter")
        for model, count in self.llm_requests_total.items():
            lines.append(f'forge_llm_requests_total{{model="{model}"}} {count}')

        # llm tokens
        lines.append("# HELP forge_llm_tokens_total Total LLM tokens consumed")
        lines.append("# TYPE forge_llm_tokens_total counter")
        for kind, count in self.llm_tokens_total.items():
            lines.append(f'forge_llm_tokens_total{{type="{kind}"}} {count}')

        # tool calls
        lines.append("# HELP forge_tool_calls_total Total tool invocations by tool name")
        lines.append("# TYPE forge_tool_calls_total counter")
        for tool, count in self.tool_calls_total.items():
            lines.append(f'forge_tool_calls_total{{tool="{tool}"}} {count}')

        # verification failures
        lines.append("# HELP forge_verification_failures_total Total failed verification runs")
        lines.append("# TYPE forge_verification_failures_total counter")
        lines.append(f"forge_verification_failures_total {self.verification_failures_total}")

        return "\n".join(lines) + "\n"


# Global singleton registry
metrics = MetricsRegistry()
