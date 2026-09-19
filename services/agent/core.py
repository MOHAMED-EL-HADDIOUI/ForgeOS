"""Agent orchestration core: provider → LLM client → agents → tools (ADR-004).

The model only ever acts through Tool objects. Every invocation returns a
ToolEvent that the caller persists. No LLM calls live in route handlers.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from packages.types.contracts import Plan, ToolEvent


@dataclass
class ModelProvider:
    """Any OpenAI-compatible endpoint (ADR-006)."""

    base_url: str
    api_key: str
    model: str
    timeout_s: int = 120
    max_tokens: int = 4096


class LLMClient:
    def __init__(self, provider: ModelProvider) -> None:
        self.provider = provider

    def chat(self, messages: list[dict[str, str]], *, json_mode: bool = False) -> tuple[str, dict[str, int]]:
        payload: dict[str, Any] = {
            "model": self.provider.model,
            "messages": messages,
            "max_tokens": self.provider.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        started = time.monotonic()
        with httpx.Client(timeout=self.provider.timeout_s) as http:
            resp = http.post(
                self.provider.base_url.rstrip("/") + "/chat/completions",
                headers={"Authorization": f"Bearer {self.provider.api_key}"},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
        latency_ms = int((time.monotonic() - started) * 1000)
        usage = data.get("usage", {})
        text = data["choices"][0]["message"]["content"]
        return text, {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "latency_ms": latency_ms,
        }


@dataclass
class Tool:
    name: str
    description: str
    handler: Callable[[dict[str, Any]], str]

    def invoke(self, arguments: dict[str, Any]) -> ToolEvent:
        started = time.monotonic()
        try:
            out = self.handler(arguments)
            return ToolEvent(
                tool=self.name, arguments=arguments, success=True,
                duration_ms=int((time.monotonic() - started) * 1000),
                output_summary=out[:2000],
            )
        except Exception as exc:  # tools must never crash the run loop
            return ToolEvent(
                tool=self.name, arguments=arguments, success=False,
                duration_ms=int((time.monotonic() - started) * 1000),
                output_summary="", error=f"{type(exc).__name__}: {exc}",
            )


class Agent:
    name = "agent"

    def __init__(self, llm: LLMClient, tools: list[Tool] | None = None) -> None:
        self.llm = llm
        self.tools: dict[str, Tool] = {t.name: t for t in (tools or [])}


PLANNER_SYSTEM = """You are the ForgeOS Planner. Given a task and repository context, \
output ONLY a JSON object with keys: goal, assumptions[], affected_files[], \
steps[{title,detail,files[]}], tests_required[], risks[], verification_plan[]. \
Be concrete: name files, commands, and observable outcomes."""


class PlannerAgent(Agent):
    name = "planner"

    def plan(self, task: str, repo_context: str) -> tuple[Plan, dict[str, int]]:
        text, usage = self.llm.chat(
            [
                {"role": "system", "content": PLANNER_SYSTEM},
                {"role": "user", "content": f"TASK:\n{task}\n\nREPOSITORY CONTEXT:\n{repo_context[:12000]}"},
            ],
            json_mode=True,
        )
        import json

        return Plan.model_validate(json.loads(text)), usage


CODER_SYSTEM = """You are the ForgeOS Coding agent. You modify code only via the \
provided tools, preserve project conventions, keep diffs minimal, and never \
claim a test passed without tool output proving it."""


class CodingAgent(Agent):
    name = "coding"

    def next_action(self, goal: str, history: str) -> tuple[str, dict[str, Any]]:
        """Ask the model which single tool to invoke next. Returns (tool, args)."""
        import json

        tool_list = "\n".join(f"- {t.name}: {t.description}" for t in self.tools.values())
        text, _ = self.llm.chat(
            [
                {"role": "system", "content": CODER_SYSTEM},
                {"role": "user", "content": (
                    f"GOAL:\n{goal}\n\nAVAILABLE TOOLS:\n{tool_list}\n\n"
                    f"HISTORY:\n{history[-6000:]}\n\n"
                    'Reply with ONLY JSON: {"tool": "<name>", "arguments": {...}}'
                )},
            ],
            json_mode=True,
        )
        data = json.loads(text)
        return data["tool"], data.get("arguments", {})


__all__ = ["Agent", "CodingAgent", "LLMClient", "ModelProvider", "PlannerAgent", "Tool", "ToolEvent"]
