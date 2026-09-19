"""Live M1 demo run: Issue #142 through the REAL agent layer (Ollama local model).

Flow: reproduce (pytest, expect 2 failures) → planner (LLM, structured JSON) →
coding loop (tool calls only, max 8 steps) → verify (pytest) → report JSON.

Every stage prints real tool/model output. Nothing is hardcoded: if the model
or tests fail, this script says so.

Usage (repo root):
  python tests/live_demo_run.py
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, ".")

from services.agent.core import CodingAgent, LLMClient, ModelProvider, PlannerAgent
from services.agent.tools import build_tools

MODEL = os.environ.get("FORGE_DEMO_MODEL", "ornith:latest")
BASE_URL = os.environ.get("FORGE_DEMO_BASE_URL", "http://localhost:11434/v1")
TASK = "Fix ZeroDivisionError in calculate_total when discount_pct is exactly 100. Return 0.0 for a 100% discount."
MAX_STEPS = 8


def sh(cmd: str, cwd: str) -> tuple[int, str]:
    out = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=300, check=False)
    return out.returncode, (out.stdout + out.stderr)[-3000:]


def extract_json(text: str) -> dict:
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m:
        text = m.group(1)
    start = text.find("{")
    end = text.rfind("}")
    return json.loads(text[start:end + 1])


def main() -> int:
    provider = ModelProvider(base_url=BASE_URL, api_key="ollama", model=MODEL, timeout_s=300)
    llm = LLMClient(provider)

    # 1. Workspace: fresh copy of the demo target (the "cloned repo").
    ws = tempfile.mkdtemp(prefix="forge-demo-run-")
    for f in ("orders.py", "test_orders.py"):
        shutil.copy(os.path.join("forgeos-demo-target", f), os.path.join(ws, f))
    print(f"[workspace] {ws}")

    # 2. Reproduce.
    code, logs = sh("python -m pytest test_orders.py -q", ws)
    print(f"[reproduce] exit={code}")
    print(logs[-800:])
    assert code != 0, "expected failing tests pre-fix"

    # 3. Plan (real LLM call, JSON mode w/ fence-tolerant fallback).
    with open(os.path.join(ws, "orders.py"), encoding="utf-8") as f:
        repo_ctx = f.read()
    try:
        plan, usage = PlannerAgent(llm).plan(TASK, repo_ctx)
    except Exception:
        raw, usage = llm.chat(
            [{"role": "user", "content": f"Output ONLY JSON with keys goal, assumptions, affected_files, "
              f"steps, tests_required, risks, verification_plan. TASK: {TASK}\nCODE:\n{repo_ctx}"}])
        from packages.types.contracts import Plan
        plan = Plan.model_validate(extract_json(raw))
    print(f"[plan] tokens={usage} goal={plan.goal}")
    print(f"[plan] affected={plan.affected_files}")
    for s in plan.steps:
        print(f"  - {s.title}")

    # 4. Coding loop: model picks one tool per step; we persist each event.
    tools = {t.name: t for t in build_tools(ws)}
    history = f"Reproduction output:\n{logs[-1500:]}"
    events = []
    for step in range(1, MAX_STEPS + 1):
        try:
            name, args = CodingAgent(llm).next_action(TASK, history)
        except Exception as e:
            print(f"[coding] step {step}: model error: {e}")
            break
        if name not in tools:
            print(f"[coding] step {step}: unknown tool {name!r}, stopping")
            break
        ev = tools[name].invoke(args)
        events.append(ev)
        print(f"[coding] step {step}: {name} success={ev.success} "
              f"{(ev.error or ev.output_summary[:200]).replace(chr(10), ' | ')}")
        history += f"\nStep {step} {name}: {(ev.error or ev.output_summary[:1000])}"
        code, logs = sh("python -m pytest test_orders.py -q", ws)
        if code == 0:
            print(f"[coding] tests green after step {step}")
            history += "\nTests now pass."
            break

    # 5. Verify (full suite, real run).
    code, logs = sh("python -m pytest test_orders.py -v", ws)
    print(f"[verify] exit={code}\n{logs[-1200:]}")

    import subprocess as sp
    diff = sp.run("git diff --no-index -- /dev/null /dev/null", shell=True, capture_output=True, check=False)
    _ = diff  # workspace isn't a repo; show the final file instead
    with open(os.path.join(ws, "orders.py"), encoding="utf-8") as f:
        final = f.read()
    print("[final orders.py]\n" + final[:1500])

    report = {
        "status": "verified" if code == 0 else "failed",
        "model": MODEL,
        "reproduced": True,
        "tool_steps": len(events),
        "tests_exit": code,
        "plan_goal": plan.goal,
    }
    print("[report] " + json.dumps(report, indent=2))
    with open("tests/last_demo_report.json", "w") as f:
        json.dump(report, f, indent=2)
    return 0 if code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
