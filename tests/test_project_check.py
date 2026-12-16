"""Tests for the VLA research environment diagnostic."""
from project_check import REQUIRED_MODULES, build_report


def _modules():
    return {name: True for name in REQUIRED_MODULES}


def test_project_check_passes_when_vla_research_prerequisites_are_present():
    report = build_report(
        python_version=(3, 12),
        modules=_modules(),
        git_info={"available": True, "commit": "abc1234", "working_tree_clean": True},
    )
    assert report["project_check_passed"] is True
    assert report["provider_api_calls"] == 0
    assert report["vla_checkpoint_loaded"] is False
    assert all(check["passed"] for check in report["checks"])


def test_project_check_does_not_require_browser_or_provider_sdk_packages():
    modules = _modules()
    report = build_report(
        python_version=(3, 12),
        modules=modules,
        git_info={"available": True, "commit": "abc1234", "working_tree_clean": True},
    )
    checked = {item["name"] for item in report["checks"]}
    assert "python_package:playwright" not in checked
    assert "python_package:openai" not in checked
    assert "playwright_chromium" not in checked


def test_project_check_fails_when_a_required_package_is_missing():
    modules = _modules()
    modules["mujoco"] = False
    report = build_report(
        python_version=(3, 12),
        modules=modules,
        git_info={"available": True, "commit": "abc1234", "working_tree_clean": True},
    )
    assert report["project_check_passed"] is False


def test_project_check_fails_for_unsupported_old_python():
    report = build_report(
        python_version=(3, 10),
        modules={name: True for name in REQUIRED_MODULES},
        git_info={"available": False},
    )
    assert report["project_check_passed"] is False


def test_empty_module_override_is_respected():
    report = build_report(
        python_version=(3, 12),
        modules={},
        git_info={"available": False},
    )
    assert report["project_check_passed"] is False
