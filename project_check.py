"""No-cost environment diagnostic for the VLA team doctoral research project.

Run: python project_check.py

This checks the shared research UI, test, RGB, and MuJoCo environment only.
It does not load a VLA checkpoint, call a provider API, or run an experiment.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REQUIRED_MODULES = (
    "pytest",
    "streamlit",
    "pandas",
    "plotly",
    "PIL",
    "mujoco",
)


def _git_info() -> dict[str, Any]:
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            check=True, capture_output=True, text=True, timeout=3,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--short"],
            check=True, capture_output=True, text=True, timeout=3,
        ).stdout.strip()
        return {"available": True, "commit": commit, "working_tree_clean": not status}
    except (OSError, subprocess.SubprocessError):
        return {"available": False, "commit": None, "working_tree_clean": None}


def _module_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False


def build_report(
    *,
    python_version: tuple[int, int] | None = None,
    modules: dict[str, bool] | None = None,
    git_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a testable report from already detected local prerequisites."""
    version = python_version if python_version is not None else (
        sys.version_info.major, sys.version_info.minor
    )
    module_state = modules if modules is not None else {
        name: _module_available(name) for name in REQUIRED_MODULES
    }
    checks = [{
        "name": "python_version",
        "passed": version >= (3, 11),
        "detail": f"{version[0]}.{version[1]} (minimum 3.11; recommended 3.11–3.13)",
    }]
    for name in REQUIRED_MODULES:
        checks.append({
            "name": f"python_package:{name}",
            "passed": bool(module_state.get(name, False)),
            "detail": "available" if module_state.get(name, False)
                      else "missing; install requirements.txt",
        })

    git = git_info if git_info is not None else _git_info()
    checks.append({
        "name": "git_repository",
        "passed": bool(git.get("available")),
        "detail": (
            f"commit {git.get('commit')}; working tree "
            + ("clean" if git.get("working_tree_clean") else "has local changes")
            if git.get("available") else "Git metadata unavailable (not a cloned repository?)"
        ),
    })
    return {
        "project_check_passed": all(
            item["passed"] for item in checks if item["name"] != "git_repository"
        ),
        "provider_api_calls": 0,
        "vla_checkpoint_loaded": False,
        "checks": checks,
        "next_steps": [
            "python -m compileall -q vla_team",
            'python -m unittest discover -s tests -p "test_vla_team*.py" -v',
            "python -m vla_team.cli --episodes 1000 --robots 3 --marginal-error 0.2 --correlation 0.6 --seed 7",
            "streamlit run app.py",
        ],
        "note": (
            "This checks local prerequisites only. It does not validate VLA checkpoint "
            "compatibility, provider credentials, empirical results, or physical safety."
        ),
    }


def main() -> int:
    report = build_report()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["project_check_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
