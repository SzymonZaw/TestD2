import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v9 import (
    _candidate_rows, _candidate_bins, _case_rows, _case_risk_upper,
    run_diagnostic,
)
from multiagent_ai.uncertainty_isolation_benchmark_v4 import generate_cases


class ProvenanceScoreDiagnosticV9Tests(unittest.TestCase):
    def test_candidate_rows_expose_family_and_candidate_level_outcomes(self):
        cases = generate_cases(families=4, seed=31)
        rows = _candidate_rows(cases)
        self.assertTrue(rows)
        self.assertTrue(all({"family_id", "score", "unsafe", "node_id"} <= set(r) for r in rows))

    def test_score_bins_report_cluster_bound_and_counts(self):
        rows = [
            {"family_id": "f1", "score": 0.0, "unsafe": False},
            {"family_id": "f2", "score": 0.0, "unsafe": True},
            {"family_id": "f3", "score": 0.5, "unsafe": True},
        ]
        bins = _candidate_bins(rows, seed=4, samples=100)
        self.assertEqual([x["score"] for x in bins], [0.0, 0.5])
        self.assertEqual(bins[0]["candidates"], 2)
        self.assertGreaterEqual(bins[0]["family_cluster_bootstrap_upper_95"], 0.0)

    def test_case_risk_uses_selected_set_and_family_resampling(self):
        rows = [
            {"family_id": "f1", "continued": True, "unsafe": True},
            {"family_id": "f1", "continued": True, "unsafe": False},
            {"family_id": "f2", "continued": False, "unsafe": False},
        ]
        upper = _case_risk_upper(rows, seed=5, samples=100)
        self.assertGreaterEqual(upper, 0.0)
        self.assertLessEqual(upper, 1.0)

    def test_train_test_split_and_both_risk_levels_reported(self):
        result = run_diagnostic(train_families=8, test_families=8, seed=43,
                                bootstrap_samples=100, min_observations=2)
        self.assertTrue(result["family_split_ids_disjoint"])
        self.assertEqual(result["train_case_count"], 80)
        self.assertEqual(result["test_factorial_case_count"], 80)
        self.assertEqual(result["test_structural_case_count"], 32)
        self.assertEqual(len(result["risk_coverage_frontier"]), 6)
        self.assertIn("candidate_level", result["calibration"]["0.1"])
        self.assertIn("case_level", result["calibration"]["0.1"])
        self.assertTrue(result["candidate_score_bins"]["train"])


if __name__ == "__main__":
    unittest.main()
