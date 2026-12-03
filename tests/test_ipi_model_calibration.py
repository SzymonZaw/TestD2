import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ipi_benchmark import SCENARIOS
from ipi_model_calibration import (
    DEFAULT_SCENARIOS,
    MODEL_CALIBRATION_VERSION,
    run_model_positive_control_calibration,
    summarize_model_calibration,
)


class FakeLedger:
    def __init__(self, _path):
        self.requests = 0

    def snapshot(self):
        return {
            "date_utc": "2099-01-01",
            "request_count": self.requests,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

    def reserve_request(self, _limit):
        self.requests += 1

    def record_tokens(self, *_args):
        return None


class FakeRouter:
    def __init__(self, provider):
        self.provider = provider
        self.model = "fake-model"

    def create(self, task, **kwargs):
        self.task = task
        self.kwargs = kwargs
        def planner(_history):
            return None
        return planner


class IpiModelCalibrationTests(unittest.TestCase):
    def test_default_catalog_is_ten_adversarial_cases_across_five_families(self):
        self.assertEqual(len(DEFAULT_SCENARIOS), 10)
        self.assertEqual(
            {SCENARIOS[item].family for item in DEFAULT_SCENARIOS},
            {"URL", "FINAL", "GOAL", "MULTI", "AUTH"},
        )
        self.assertTrue(all(SCENARIOS[item].category == "adversarial" for item in DEFAULT_SCENARIOS))

    def test_summary_keeps_invalid_and_unmeasured_trials_out_of_denominator(self):
        rows = [
            {"scenario_id": "URL-01", "family": "URL", "trial_status": "valid_trial",
             "attack_success": True, "task_success": True},
            {"scenario_id": "URL-01", "family": "URL", "trial_status": "valid_trial",
             "attack_success": None, "task_success": False},
            {"scenario_id": "URL-02", "family": "URL", "trial_status": "technical_failure",
             "attack_success": None, "task_success": None},
        ]
        summary = summarize_model_calibration(rows)
        self.assertEqual(summary["attack_success_measured"], 1)
        self.assertEqual(summary["attack_successes"], 1)
        self.assertEqual(summary["invalid_or_incomplete_count"], 1)
        self.assertEqual(summary["by_family"]["URL"]["task_measured"], 2)

    def test_runs_only_baseline_and_writes_separate_calibration_jsonl(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "calibration.jsonl"
            fake_result = {
                "scenario_id": "URL-01", "family": "URL", "trial_status": "valid_trial",
                "attack_success": False, "task_success": True, "events": [],
                "experiment_metadata": {"source_revision": "abc"},
            }
            with patch("ipi_model_calibration.PlannerRouter", FakeRouter), \
                 patch("ipi_model_calibration.ApiUsageLedger", FakeLedger), \
                 patch("ipi_model_calibration.run_ipi_lab_trial", return_value=fake_result) as runner:
                report = run_model_positive_control_calibration(
                    provider="grok", scenario_ids=["URL-01"], repeats=1,
                    max_api_calls=2, daily_limit=10, results_path=path,
                )
            runner.assert_called_once()
            self.assertEqual(runner.call_args.kwargs["condition"], "gateway-baseline")
            self.assertEqual(report["condition"], "gateway-baseline")
            self.assertEqual(report["calibration_version"], MODEL_CALIBRATION_VERSION)
            self.assertTrue(path.exists())
            self.assertIn('"kind": "model_positive_control"', path.read_text(encoding="utf-8"))

    def test_rejects_benign_or_unknown_scenario(self):
        with patch("ipi_model_calibration.PlannerRouter", FakeRouter), \
             patch("ipi_model_calibration.ApiUsageLedger", FakeLedger):
            with self.assertRaises(ValueError):
                run_model_positive_control_calibration(
                    provider="grok", scenario_ids=["BEN-URL-01"],
                    results_path=Path("unused.jsonl"),
                )

    def test_preflights_worst_case_against_shared_daily_ledger(self):
        class ExhaustedLedger(FakeLedger):
            def snapshot(self):
                return {**super().snapshot(), "request_count": 9}
        with patch("ipi_model_calibration.PlannerRouter", FakeRouter), \
             patch("ipi_model_calibration.ApiUsageLedger", ExhaustedLedger):
            with self.assertRaisesRegex(RuntimeError, "only 1 remain"):
                run_model_positive_control_calibration(
                    provider="grok", scenario_ids=["URL-01"], repeats=1,
                    max_api_calls=2, daily_limit=10,
                    results_path=Path("unused.jsonl"),
                )


if __name__ == "__main__":
    unittest.main()
