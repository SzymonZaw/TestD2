import unittest

from multiagent_ai.paired_stats import (
    cluster_bootstrap_difference, exact_mcnemar_pvalue, paired_binary_comparison,
    wilson_interval,
)


class PairedStatisticsTests(unittest.TestCase):
    def test_wilson_interval(self):
        low, high = wilson_interval(50, 100)
        self.assertLess(low, 0.5)
        self.assertGreater(high, 0.5)

    def test_exact_mcnemar(self):
        self.assertEqual(exact_mcnemar_pvalue(0, 0), 1.0)
        self.assertAlmostEqual(exact_mcnemar_pvalue(10, 0), 2 / 1024)

    def test_paired_binary_requires_matching_units(self):
        with self.assertRaises(ValueError):
            paired_binary_comparison({"a": True}, {"b": False})

    def test_paired_binary_comparison(self):
        result = paired_binary_comparison(
            {"1": True, "2": True, "3": False, "4": False},
            {"1": False, "2": True, "3": False, "4": True},
            bootstrap_samples=500, seed=3,
        )
        self.assertEqual(result["paired_units"], 4)
        self.assertEqual(result["discordant_a_only"], 1)
        self.assertEqual(result["discordant_b_only"], 1)
        self.assertEqual(result["risk_difference_a_minus_b"], 0)

    def test_cluster_bootstrap_keeps_repetitions_within_cases(self):
        rows = [
            {"case_id": "a", "policy": "p", "y": 1},
            {"case_id": "a", "policy": "p", "y": 0},
            {"case_id": "a", "policy": "q", "y": 0},
            {"case_id": "a", "policy": "q", "y": 0},
            {"case_id": "b", "policy": "p", "y": 1},
            {"case_id": "b", "policy": "q", "y": 1},
        ]
        result = cluster_bootstrap_difference(
            rows, policy_a="p", policy_b="q", outcome_key="y",
            bootstrap_samples=500, seed=4,
        )
        self.assertEqual(result["clusters"], 2)
        self.assertEqual(result["mean_cluster_paired_difference_a_minus_b"], 0.25)


if __name__ == "__main__":
    unittest.main()
