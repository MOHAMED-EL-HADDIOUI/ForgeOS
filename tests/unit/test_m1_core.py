"""M1 unit tests: indexer symbols + RRF fusion + verification-status honesty rules."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.indexer.index import index_directory, reciprocal_rank_fusion  # noqa: E402


def test_rrf_prefers_consensus():
    ranked = reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "c"]])
    assert ranked[0] in ("a", "b") and ranked[-1] == "c"


def test_demo_target_index_finds_symbols(tmp_path):
    src = tmp_path / "orders.py"
    src.write_text("def calculate_total(x):\n    return x\n\nclass Order:\n    pass\n")
    files = index_directory(tmp_path)
    assert len(files) == 1
    kinds = {(s["kind"], s["name"]) for s in files[0].symbols}
    assert ("function", "calculate_total") in kinds
    assert ("class", "Order") in kinds


def test_tool_event_schema_has_evidence_fields():
    from packages.types.contracts import ToolEvent

    ev = ToolEvent(tool="run_tests", arguments={}, success=True, duration_ms=5,
                   output_summary="5 passed")
    assert ev.success and ev.duration_ms >= 0 and "passed" in ev.output_summary
