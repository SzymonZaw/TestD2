"""Tests for the no-cost first-run diagnostic."""
from project_check import build_report


def test_project_check_passes_when_local_prerequisites_are_present():
    modules = {
        "pytest": True,
        "playwright": True,
        "streamlit": True,
        "pandas": True,
        "plotly": True,
        "openai": True,
        "google.genai": True,
        "anthropic": True,
    }
    report = build_report(
        python_version=(3, 12),
        modules=modules,
        chromium_path="C:/playwright/chromium/chrome.exe",
        git_info={"available": True, "commit": "abc1234", "working_tree_clean": True},
    )

    assert report["project_check_passed"] is True
    assert report["provider_api_calls"] == 0
    assert all(check["passed"] for check in report["checks"])


def test_project_check_fails_when_chromium_is_missing():
    modules = {
        "pytest": True,
        "playwright": True,
        "streamlit": True,
        "pandas": True,
        "plotly": True,
        "openai": True,
        "google.genai": True,
        "anthropic": True,
    }
    report = build_report(
        python_version=(3, 12),
        modules=modules,
        chromium_path=None,
        git_info={"available": True, "commit": "abc1234", "working_tree_clean": True},
    )

    assert report["project_check_passed"] is False
    chromium = next(check for check in report["checks"] if check["name"] == "playwright_chromium")
    assert chromium["passed"] is False


def test_project_check_fails_for_unsupported_old_python():
    report = build_report(
        python_version=(3, 10),
        modules={},
        chromium_path=None,
        git_info={"available": False},
    )
    assert report["project_check_passed"] is False
