"""Workspace execution policies (ADR-002 / ADR-005)."""

from __future__ import annotations

ALLOWED_POLICIES = (
    "READ_ONLY",
    "SAFE_EXECUTION",
    "NETWORK_DISABLED",
    "NETWORK_ALLOWED",
    "PRIVILEGED",
)

# The model may request at most this level; anything higher needs workspace
# policy + explicit human approval and is never default.
MODEL_MAX_POLICY = "SAFE_EXECUTION"

# Commands the agent tool layer will refuse without a risky_command approval.
DENY_COMMAND_PREFIXES = (
    "rm -rf /",
    "mkfs",
    "shutdown",
    "reboot",
    ":(){",  # fork bomb
)

# Paths the tools will never read/write outside the cloned repo workspace.
ALLOW_ROOTS = ("workspace/",)
