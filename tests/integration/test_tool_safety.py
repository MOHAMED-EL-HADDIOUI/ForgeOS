"""M1 integration: agent tools stay inside the workspace; deny-list enforced."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.agent.tools import build_tools  # noqa: E402


def test_write_then_read_roundtrip(tmp_path):
    tools = {t.name: t for t in build_tools(tmp_path)}
    assert tools["write_file"].invoke({"path": "a.txt", "content": "hi"}).success
    ev = tools["read_file"].invoke({"path": "a.txt"})
    assert ev.success and "hi" in ev.output_summary


def test_path_escape_blocked(tmp_path):
    tools = {t.name: t for t in build_tools(tmp_path)}
    ev = tools["read_file"].invoke({"path": "../outside.txt"})
    assert not ev.success and "PermissionError" in (ev.error or "")


def test_dangerous_command_denied(tmp_path):
    tools = {t.name: t for t in build_tools(tmp_path)}
    ev = tools["run_command"].invoke({"command": "rm -rf / --no-preserve-root"})
    assert not ev.success
