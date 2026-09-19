"""Unit tests for 9-Gate Verification Engine (Section 14)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.executor.sandbox import VerificationEngine


def test_verification_engine_fails_on_failing_tests(tmp_path):
    (tmp_path / "test_sample.py").write_text("def test_broken(): assert False\n", encoding="utf-8")
    engine = VerificationEngine()
    outcome = engine.verify(str(tmp_path), test_command="python -m pytest test_sample.py -q")

    assert outcome.status == "failed"
    assert outcome.tests_failed >= 1
    assert any(c["name"] == "unit_tests" and not c["passed"] for c in outcome.checks)


def test_verification_engine_passes_on_clean_tests(tmp_path):
    (tmp_path / "test_sample.py").write_text("def test_clean(): assert 1 + 1 == 2\n", encoding="utf-8")
    engine = VerificationEngine()
    outcome = engine.verify(
        str(tmp_path),
        test_command="python -m pytest test_sample.py -q",
        diff="+ # clean change\n",
        plan_goal="Test math addition",
    )

    assert outcome.status == "verified"
    assert outcome.tests_passed >= 1
    assert outcome.tests_failed == 0
    assert outcome.security_findings == 0
    assert len(outcome.checks) == 9  # All 9 verification gates evaluated
