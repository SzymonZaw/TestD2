import unittest

from multiagent_ai.m17_10_multiseed_bootstrap import (
    bootstrap_mean_ci, run_multiseed,
)


class M1710Tests(unittest.TestCase):
    def test_bootstrap_ci_is_deterministic_and_contains_sample_mean(self):
        a = bootstrap_mean_ci([1.0, 2.0, 3.0, 4.0], resamples=200, seed=31)
        b = bootstrap_mean_ci([1.0, 2.0, 3.0, 4.0], resamples=200, seed=31)
        self.assertEqual(a, b)
        self.assertAlmostEqual(a["mean"], 2.5)
        self.assertLessEqual(a["lower"], a["upper"])

    def test_bootstrap_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            bootstrap_mean_ci([], resamples=100)
        with self.assertRaises(ValueError):
            bootstrap_mean_ci([1.0], resamples=0)

    def test_multiseed_grid_and_paired_intervals(self):
        result = run_multiseed(
            replicates_per_seed=1, seeds=2, bootstrap_resamples=100, seed_start=17
        )
        self.assertEqual(result["world_count"], 392)
        self.assertEqual(result["seed_count"], 2)
        self.assertEqual(result["samples_per_cell"], 2)
        self.assertEqual(result["total_samples"], 18)
        self.assertEqual(len(result["cells"]), 9)
        for cell in result["cells"]:
            for metric in ("brier", "log_loss", "ece_10", "false_edge_rate"):
                ci = cell["metrics_joint_minus_independent"][metric]
                self.assertEqual(ci["resamples"], 100)
                self.assertLessEqual(ci["lower"], ci["upper"])

    def test_requires_multiple_seeds(self):
        with self.assertRaises(ValueError):
            run_multiseed(replicates_per_seed=1, seeds=1, bootstrap_resamples=100)


if __name__ == "__main__":
    unittest.main()
