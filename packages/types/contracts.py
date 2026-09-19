"""Shared M1 contracts: planner output, tool events, verification report."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class PlanStep(BaseModel):
    title: str
    detail: str = ""
    files: list[str] = Field(default_factory=list)


class Plan(BaseModel):
    goal: str
    assumptions: list[str] = Field(default_factory=list)
    affected_files: list[str] = Field(default_factory=list)
    steps: list[PlanStep] = Field(default_factory=list)
    tests_required: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    verification_plan: list[str] = Field(default_factory=list)


class ToolEvent(BaseModel):
    tool: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    success: bool = True
    duration_ms: int = 0
    output_summary: str = ""
    error: str | None = None


class VerificationCheck(BaseModel):
    name: str
    passed: bool
    detail: str = ""


class VerificationReport(BaseModel):
    status: Literal["verified", "failed", "pending"] = "pending"
    checks: list[VerificationCheck] = Field(default_factory=list)
    tests_passed: int = 0
    tests_failed: int = 0
    security_findings: int = 0
    lint_errors: int = 0
    duration_ms: int = 0
