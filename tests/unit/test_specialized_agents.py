"""Unit tests for Specialized Agents (Section 7)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.agent.specialized import (
    DocumentationAgent,
    RepositoryAnalystAgent,
    ReviewAgent,
    SecurityAgent,
    TestAgent,
)


def test_repository_analyst_agent(tmp_path):
    (tmp_path / "main.py").write_text("import fastapi\n", encoding="utf-8")
    (tmp_path / "test_app.py").write_text("def test_ok(): pass\n", encoding="utf-8")

    analyst = RepositoryAnalystAgent(llm=None)
    profile = analyst.analyze(tmp_path)

    assert "main.py" in profile.entrypoints
    assert len(profile.test_suites) == 1
    assert "pytest" in profile.test_framework


def test_security_agent_flags_secrets_and_eval(tmp_path):
    bad_file = tmp_path / "danger.py"
    bad_file.write_text('api_key = "secret_value_1234567890"\neval("2 + 2")\n', encoding="utf-8")

    agent = SecurityAgent(llm=None)
    res = agent.audit_repository(tmp_path)

    assert not res.passed
    assert res.findings_count >= 2
    rules = [f.rule for f in res.findings]
    assert any("credentials" in r.lower() for r in rules)
    assert any("eval" in r.lower() for r in rules)


def test_review_agent_checks_diff():
    agent = ReviewAgent(llm=None)
    clean_diff = """
--- orders.py
+++ orders.py
@@ -10,3 +10,4 @@
+    if discount == 100:
+        return 0.0
"""
    res = agent.review_diff(clean_diff, "Fix discount 100 edgecase")
    assert res.status == "PASS"
    assert res.maintainability_score >= 80

    messy_diff = """
+    # TODO: fix this later
+    print("debug order")
+    except:
+        pass
"""
    bad_res = agent.review_diff(messy_diff, "Quick hack")
    assert len(bad_res.comments) >= 2
    assert bad_res.maintainability_score < 80


def test_test_agent_failure_analysis():
    agent = TestAgent(llm=None)
    logs = "FAILED test_orders.py::test_hundred_percent_discount - ZeroDivisionError: division by zero"
    analysis = agent.analyze_failure(logs)
    assert analysis["failure_count"] >= 1
    assert any("ZeroDivisionError" in err for err in analysis["errors"])


def test_documentation_agent_notes():
    agent = DocumentationAgent(llm=None)
    notes = agent.generate_release_notes("+ line added\n- line removed", "Fix ZeroDivisionError")
    assert "Release Notes" in notes
    assert "Fix ZeroDivisionError" in notes
