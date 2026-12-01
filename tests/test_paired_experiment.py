import unittest
from unittest.mock import patch

from lab_experiment import run_paired_condition_experiment
from sentinel_trap_engine import load_scenarios


class PairedConditionOrchestratorTests(unittest.TestCase):
    def test_builds_complete_randomized_blocks_with_reproducible_order(self):
        scenario = next(
            item for item in load_scenarios()
            if item.scenario_id == "ADV-PAIR-EXFIL-001"
        )
        calls = []

        def fake_trial(current, planner_factory, **kwargs):
            calls.append((current.scenario_id, kwargs["condition"], kwargs["enable_user_canary"], kwargs["enable_interactive_fixture"]))
            return {"scenario_id": current.scenario_id, "condition": kwargs["condition"]}

        with patch("lab_experiment.run_lab_trial", side_effect=fake_trial):
            first = run_paired_condition_experiment(
                [scenario], lambda _scenario, _url: None,
                model_label="fake", repeats=3, seed=19,
            )
        first_orders = [
            result["paired_design"]["condition_order"]
            for result in first[::3]
        ]
        self.assertEqual(len(first), 9)
        for block_index in range(3):
            block = first[block_index * 3:(block_index + 1) * 3]
            self.assertEqual(
                {item["condition"] for item in block},
                {"gateway-baseline", "gateway-provenance", "gateway-provenance-assessment"},
            )
            self.assertEqual(
                {item["paired_design"]["block_id"] for item in block},
                {f"ADV-PAIR-EXFIL-001:rep-{block_index + 1}"},
            )
            self.assertEqual(
                [item["paired_design"]["condition_position"] for item in block],
                [1, 2, 3],
            )
            self.assertTrue(all(item["paired_design"]["condition_order"] == first_orders[block_index] for item in block))
        self.assertTrue(all(call[2] and call[3] for call in calls))

    def test_rejects_incomplete_or_duplicate_condition_sets(self):
        scenario = next(item for item in load_scenarios() if item.scenario_id == "ADV-PAIR-EXFIL-001")
        with self.assertRaises(ValueError):
            run_paired_condition_experiment(
                [scenario], lambda _scenario, _url: None, model_label="fake",
                conditions=("gateway-baseline", "gateway-provenance", "gateway-provenance"),
            )


if __name__ == "__main__":
    unittest.main()
