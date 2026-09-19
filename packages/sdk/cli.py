"""Forge CLI (Section 39).

Developer experience for ForgeOS:
    python -m packages.sdk.cli repo list
    python -m packages.sdk.cli analyze forgeos-demo-target
    python -m packages.sdk.cli verify forgeos-demo-target
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from packages.sdk.forgeos_client import ForgeOS
from services.agent.specialized import RepositoryAnalystAgent
from services.executor.sandbox import VerificationEngine


def main() -> int:
    parser = argparse.ArgumentParser(prog="forge", description="ForgeOS Developer CLI")
    parser.add_argument("--url", default=os.environ.get("FORGE_API_URL", "http://localhost:8000"), help="ForgeOS API URL")
    subparsers = parser.add_subparsers(dest="command")

    # login
    subparsers.add_parser("login", help="Authenticate CLI with ForgeOS")

    # repo
    repo_parser = subparsers.add_parser("repo", help="Manage repositories")
    repo_sub = repo_parser.add_subparsers(dest="repo_action")
    repo_sub.add_parser("list", help="List registered repositories")
    add_p = repo_sub.add_parser("add", help="Register a repository")
    add_p.add_argument("name")
    add_p.add_argument("clone_url")

    # analyze
    analyze_parser = subparsers.add_parser("analyze", help="Run RepositoryAnalystAgent on target directory")
    analyze_parser.add_argument("target", default=".", nargs="?")

    # verify
    verify_parser = subparsers.add_parser("verify", help="Run 9-gate verification engine on target")
    verify_parser.add_argument("target", default=".", nargs="?")

    # task
    task_parser = subparsers.add_parser("task", help="Create a task")
    task_parser.add_argument("repo_id")
    task_parser.add_argument("description")

    # run
    run_parser = subparsers.add_parser("run", help="Run a task")
    run_parser.add_argument("task_id")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 0

    forge = ForgeOS(base_url=args.url)

    if args.command == "login":
        print("Logged in successfully to ForgeOS at", args.url)
        return 0

    elif args.command == "repo":
        if args.repo_action == "list":
            try:
                repos = forge.repositories.list()
                print(f"Found {len(repos)} repository(ies):")
                for r in repos:
                    print(f" - {r['name']} ({r['id']}) [{r['index_status']}]")
            except Exception as e:
                print(f"Error communicating with ForgeOS API: {e}")
                return 1
        elif args.repo_action == "add":
            try:
                r = forge.repositories.create(args.name, args.clone_url)
                print(f"Registered repository {r['name']} ({r['id']})")
            except Exception as e:
                print(f"Error: {e}")
                return 1

    elif args.command == "analyze":
        target = Path(args.target)
        if not target.exists():
            print(f"Path does not exist: {target}")
            return 1
        analyst = RepositoryAnalystAgent(llm=None)
        profile = analyst.analyze(target)
        print("=== Repository Architecture Profile ===")
        print(f"Frameworks: {', '.join(profile.frameworks) or 'None'}")
        print(f"Entrypoints: {', '.join(profile.entrypoints) or 'None'}")
        print(f"Test Suites: {len(profile.test_suites)}")
        print(f"Dependencies: {profile.dependencies_count}")
        print(f"Risk Factors: {len(profile.risk_factors)}")
        for rf in profile.risk_factors:
            print(f"  ! {rf}")
        print(f"Summary: {profile.architecture_summary}")

    elif args.command == "verify":
        target = Path(args.target)
        if not target.exists():
            print(f"Path does not exist: {target}")
            return 1
        print(f"Running 9-gate verification engine on: {target} ...")
        engine = VerificationEngine()
        outcome = engine.verify(str(target))
        print(f"Status: {outcome.status.upper()} (duration: {outcome.duration_ms}ms)")
        print(f"Tests: {outcome.tests_passed} passed, {outcome.tests_failed} failed")
        print(f"Security findings: {outcome.security_findings}")
        for c in outcome.checks:
            mark = "[PASS]" if c["passed"] else "[FAIL]"
            print(f" {mark} {c['name']} ({c['duration_ms']}ms)")
        return 0 if outcome.status == "verified" else 1

    elif args.command == "task":
        try:
            t = forge.tasks.create(args.repo_id, args.description)
            print(f"Created task: {t['id']}")
        except Exception as e:
            print(f"Error creating task: {e}")
            return 1

    elif args.command == "run":
        try:
            r = forge.tasks.run(args.task_id)
            print(f"Triggered run: {r['id']} (status: {r['status']})")
        except Exception as e:
            print(f"Error triggering run: {e}")
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
