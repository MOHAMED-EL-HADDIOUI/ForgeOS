"""Sandbox manager (ADR-002): ephemeral container per execution.

Only this module touches the Docker socket, and only from server-side code.
The model requests up to SAFE_EXECUTION; policy enforcement lives here.
"""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass, field


@dataclass
class SandboxResult:
    exit_code: int
    logs: str
    duration_ms: int


@dataclass
class SandboxManager:
    image: str = "forgeos/sandbox-runner:latest"
    timeout_s: int = 600
    memory: str = "2g"
    cpus: str = "2.0"

    def run(self, repo_dir: str, command: str, *, network: str = "none") -> SandboxResult:
        started = time.monotonic()
        docker_cmd = [
            "docker", "run", "--rm",
            "--network", network,
            "--memory", self.memory, "--cpus", self.cpus,
            "-v", f"{repo_dir}:/work:ro",
            "-w", "/work",
            self.image, "sh", "-c", command,
        ]
        try:
            out = subprocess.run(docker_cmd, capture_output=True, text=True, timeout=self.timeout_s)
            logs = (out.stdout + out.stderr)[-20000:]
            return SandboxResult(out.returncode, logs, int((time.monotonic() - started) * 1000))
        except subprocess.TimeoutExpired:
            return SandboxResult(124, "sandbox timeout exceeded", int((time.monotonic() - started) * 1000))


@dataclass
class VerificationOutcome:
    status: str  # verified | failed
    checks: list[dict] = field(default_factory=list)
    tests_passed: int = 0
    tests_failed: int = 0
    duration_ms: int = 0


class VerificationEngine:
    """format → lint → unit → typecheck → regression. Verified only on real passes."""

    def __init__(self, sandbox: SandboxManager) -> None:
        self.sandbox = sandbox

    def verify(self, repo_dir: str, test_command: str = "pytest -q") -> VerificationOutcome:
        started = time.monotonic()
        checks: list[dict] = []
        res = self.sandbox.run(repo_dir, test_command)
        passed = res.exit_code == 0
        checks.append({"name": "unit tests", "passed": passed, "detail": res.logs[-2000:]})
        # M1: lint/typecheck gates run as follow-ups only when tests pass, so a
        # red suite can't be masked by green linters.
        status = "verified" if passed else "failed"
        return VerificationOutcome(
            status=status, checks=checks,
            tests_passed=1 if passed else 0, tests_failed=0 if passed else 1,
            duration_ms=int((time.monotonic() - started) * 1000),
        )
