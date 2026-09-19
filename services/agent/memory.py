"""Layered Agent Memory system (Section 16).

Provides:
- ShortTermMemory: ephemeral task context buffer
- RunMemory: current execution trace, decisions, and tool calls
- RepositoryMemory: persistent architecture conventions, test commands, frameworks
- HistoricalMemory: past bugs, fixes, rejected approaches, and user preferences
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass
class MemoryEntry:
    layer: str  # short_term | run | repository | historical
    key: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


class AgentMemory:
    def __init__(self) -> None:
        self._short_term: dict[str, MemoryEntry] = {}
        self._run_memory: list[MemoryEntry] = []
        self._repository_memory: dict[str, MemoryEntry] = {}
        self._historical_memory: list[MemoryEntry] = []

    def set_short_term(self, key: str, content: str, meta: dict[str, Any] | None = None) -> None:
        self._short_term[key] = MemoryEntry("short_term", key, content, meta or {})

    def get_short_term(self, key: str) -> str | None:
        entry = self._short_term.get(key)
        return entry.content if entry else None

    def record_run_step(self, step_name: str, payload: str, meta: dict[str, Any] | None = None) -> None:
        self._run_memory.append(MemoryEntry("run", step_name, payload, meta or {}))

    def get_run_history(self) -> list[MemoryEntry]:
        return list(self._run_memory)

    def set_repository_fact(self, key: str, content: str, meta: dict[str, Any] | None = None) -> None:
        self._repository_memory[key] = MemoryEntry("repository", key, content, meta or {})

    def get_repository_facts(self) -> dict[str, str]:
        return {k: v.content for k, v in self._repository_memory.items()}

    def record_historical_decision(self, key: str, decision: str, rationale: str, meta: dict[str, Any] | None = None) -> None:
        m = meta or {}
        m["rationale"] = rationale
        self._historical_memory.append(MemoryEntry("historical", key, decision, m))

    def get_historical_decisions(self) -> list[MemoryEntry]:
        return list(self._historical_memory)

    def assemble_prompt_context(self) -> str:
        """Assembles relevant memory layers into structured prompt injection."""
        sections = []
        if self._repository_memory:
            sections.append("### REPOSITORY CONVENTIONS & FACTS:\n" + "\n".join(f"- {k}: {v.content}" for k, v in self._repository_memory.items()))
        if self._historical_memory:
            sections.append("### PAST DECISIONS & FIXED PATTERNS:\n" + "\n".join(f"- {h.key}: {h.content} ({h.metadata.get('rationale', '')})" for h in self._historical_memory[-5:]))
        if self._short_term:
            sections.append("### TASK CONTEXT:\n" + "\n".join(f"- {k}: {v.content}" for k, v in self._short_term.items()))
        return "\n\n".join(sections)
