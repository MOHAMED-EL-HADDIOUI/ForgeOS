"""Unit tests for ForgeOS Python SDK & CLI (Section 39)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from packages.sdk.cli import main as cli_main
from packages.sdk.forgeos_client import ForgeOS


def test_forgeos_sdk_initialization():
    sdk = ForgeOS(base_url="http://localhost:8000", api_key="test-key")
    assert sdk.base_url == "http://localhost:8000"
    assert sdk.api_key == "test-key"
    assert hasattr(sdk, "repositories")
    assert hasattr(sdk, "tasks")
    assert hasattr(sdk, "runs")
    assert hasattr(sdk, "evaluations")


def test_cli_analyze_command(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["forge", "analyze", "forgeos-demo-target"])
    code = cli_main()
    assert code == 0
    out = capsys.readouterr().out
    assert "Repository Architecture Profile" in out
    assert "pytest" in out
