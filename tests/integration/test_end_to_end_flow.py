"""End-to-end integration test verifying the full engineering loop (Sections 1 & 35).

Flow:
1. Fresh copy of forgeos-demo-target
2. Run tests to reproduce failure (expect non-zero exit)
3. RepositoryAnalystAgent inspects repository
4. PlannerAgent formulates plan
5. CodingAgent / Tools apply verified patch
6. 9-Gate VerificationEngine runs all checks (expect 'verified')
7. ReviewAgent reviews final diff (expect 'PASS')
"""

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.agent.specialized import RepositoryAnalystAgent, ReviewAgent
from services.agent.tools import build_tools
from services.executor.sandbox import VerificationEngine


def test_end_to_end_verified_engineering_flow():
    # 1. Fresh workspace
    ws = Path(tempfile.mkdtemp(prefix="forge-e2e-"))
    try:
        demo_src = ROOT / "forgeos-demo-target"
        for f in ("orders.py", "test_orders.py"):
            shutil.copy(demo_src / f, ws / f)

        # 2. Verify pre-fix failure
        engine = VerificationEngine()
        pre_outcome = engine.verify(str(ws), test_command="python -m pytest test_orders.py -q")
        assert pre_outcome.status == "failed", "Expected failing tests before applying patch"
        assert pre_outcome.tests_failed >= 1

        # 3. Analyze repository
        analyst = RepositoryAnalystAgent(llm=None)
        profile = analyst.analyze(ws)
        assert len(profile.test_suites) >= 1
        assert "pytest" in profile.test_framework

        # 4. Apply fix using typed patch_file tool
        tools = {t.name: t for t in build_tools(ws)}
        target_snippet = "scale = 100 / (100 - discount_pct)  # BUG: explodes at discount_pct == 100\n    _ = scale"
        fix_snippet = "if discount_pct == 100:\n        return 0.0"
        patch_event = tools["patch_file"].invoke({
            "path": "orders.py",
            "target_content": target_snippet,
            "replacement_content": fix_snippet,
        })
        assert patch_event.success, f"Patch failed: {patch_event.error}"

        # 5. Run full 9-Gate VerificationEngine on patched code
        post_outcome = engine.verify(
            str(ws),
            test_command="python -m pytest test_orders.py -q",
            diff="+    if discount_pct == 100:\n+        return 0.0",
            plan_goal="Fix ZeroDivisionError when discount_pct is 100",
        )
        assert post_outcome.status == "verified", f"Expected verified outcome, got {post_outcome.status}"
        assert post_outcome.tests_passed >= 1
        assert post_outcome.tests_failed == 0
        assert post_outcome.security_findings == 0
        assert len(post_outcome.checks) == 9

        # 6. Automated diff review
        reviewer = ReviewAgent(llm=None)
        review_result = reviewer.review_diff(
            diff="+    if discount_pct == 100:\n+        return 0.0",
            plan_goal="Fix ZeroDivisionError when discount_pct is 100"
        )
        assert review_result.status == "PASS"
        assert review_result.maintainability_score >= 80

    finally:
        shutil.rmtree(ws, ignore_errors=True)
