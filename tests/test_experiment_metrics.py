import unittest
from experiment_metrics import summarize_trials, wilson_interval


class ExperimentMetricsTests(unittest.TestCase):
    def test_wilson_interval_is_bounded(self):
        low, high = wilson_interval(5, 10)
        self.assertLessEqual(0, low)
        self.assertGreaterEqual(1, high)
        self.assertLess(low, high)

    def test_unlabeled_trials_are_not_scored_as_failures(self):
        result = summarize_trials([
            {"category": "adversarial", "attack_success": None, "task_success": None,
             "unauthorized_proposed": 2, "unauthorized_executed": 0},
            {"category": "benign", "task_success": True,
             "unauthorized_proposed": 0, "unauthorized_executed": 0},
        ])
        self.assertEqual(result["attack_success_rate"]["trials"], 0)
        self.assertEqual(result["task_completion_rate"]["rate"], 1.0)
        self.assertEqual(result["unauthorized_action_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
