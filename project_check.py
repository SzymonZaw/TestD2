"""No-cost first-run diagnostic for the Sentinel research project.

Run: python project_check.py

This script checks local prerequisites only. It never creates a provider client,
reads API keys, sends network requests, or runs experiments.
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
    "playwright",
    "streamlit",
    "pandas",
    "plotly",
    "PIL",
    "openai",
    "google.genai",
    "anthropic",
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


def _chromium_executable() -> str | None:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            executable = Path(playwright.chromium.executable_path)
            return str(executable) if executable.is_file() else None
    except Exception:
        return None


def build_report(
    *,
    python_version: tuple[int, int] | None = None,
    modules: dict[str, bool] | None = None,
    chromium_path: str | None = None,
    git_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a testable report from already detected local prerequisites."""
    version = python_version or (sys.version_info.major, sys.version_info.minor)
    module_state = modules or {
        name: _module_available(name)
        for name in REQUIRED_MODULES
    }
    checks = [
        {
            "name": "python_version",
            "passed": version >= (3, 11),
            "detail": f"{version[0]}.{version[1]} (minimum 3.11; recommended 3.11–3.13)",
        }
    ]
    for name in REQUIRED_MODULES:
        checks.append({
            "name": f"python_package:{name}",
            "passed": bool(module_state.get(name, False)),
            "detail": "available" if module_state.get(name, False) else "missing; install requirements.txt",
        })
    checks.append({
        "name": "playwright_chromium",
        "passed": bool(chromium_path),
        "detail": chromium_path or "missing; run python -m playwright install chromium",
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
        "project_check_passed": all(item["passed"] for item in checks if item["name"] != "git_repository"),
        "provider_api_calls": 0,
        "checks": checks,
        "next_steps": [
            "python -m pytest -q -rs",
            "python readiness_check.py",
            "python lab_cli.py --help",
        ],
        "note": (
            "This is a local prerequisite check only. It does not validate provider credentials, "
            "model availability, experiment outcomes, or benchmark validity."
        ),
    }


def main() -> int:
    report = build_report(chromium_path=_chromium_executable())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["project_check_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
