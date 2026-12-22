import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
from multiagent_ai.uncertainty_isolation_benchmark_v8 import (
    _candidate_path, calibrate_threshold, decide, run_benchmark,
)


class HeldOutRiskCoverageV8Tests(unittest.TestCase):
    def test_candidate_score_uses_only_observed_lineage_attestation_availability(self):
        case = Case("score", "f1", 0.0, 0.0, (
            Node("root", (), (), "trusted", "trusted", False, True, "valid"),
            Node("middle", ("root",), ("root",), "trusted", "trusted", False, True, "unavailable"),
            Node("evidence", ("middle",), ("middle",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertAlmostEqual(_candidate_path(case, "evidence"), 2 / 3)

    def test_invalid_or_unknown_observed_path_is_ineligible(self):
        case = Case("invalid", "f1", 0.0, 0.0, (
            Node("root", (), (), "trusted", "unknown", False, True, "valid"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "valid"),
        ), False)
        self.assertIsNone(_candidate_path(case, "evidence"))

    def test_decision_holds_when_no_candidate_meets_calibrated_cutoff(self):
        case = Case("unverified", "f1", 0.0, 0.0, (
            Node("root", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertEqual(decide(case, -1.0), ("HOLD", ()))
        self.assertEqual(decide(case, 1.0)[0], "CONTINUE")

    def test_calibration_uses_wilson_upper_bound_not_point_estimate(self):
        cases = []
        for i in range(100):
            cases.append(Case(f"c{i}", f"f{i}", 0.0, 1.0, (
                Node("root", (), (), "trusted", "trusted", False, True, "valid"),
                Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "valid"),
            ), False))
        result = calibrate_threshold(cases, 0.05, min_candidates=30)
        self.assertEqual(result["calibration_status"], "calibrated")
        self.assertEqual(result["threshold"], 0.0)
        self.assertLessEqual(result["training_wilson_upper"], 0.05)

    def test_train_and_test_are_disjoint_and_report_family_clustered_comparisons(self):
        result = run_benchmark(train_families=8, test_families=8, seed=19,
                               bootstrap_samples=100, min_candidates=2)
        self.assertEqual(result["train_case_count"], 80)
        self.assertEqual(result["test_factorial_case_count"], 80)
        self.assertEqual(result["test_structural_case_count"], 32)
        self.assertEqual(result["test_case_count"], 112)
        self.assertEqual(result["train_family_count"], 8)
        self.assertEqual(result["test_family_count"], 8)
        self.assertTrue(result["family_split_ids_disjoint"])
        self.assertEqual(result["test_episode_count"], 112 * 4)
        self.assertEqual(result["summary"]["selective_pathwise_v6"]["cases"], 112)
        comparison = result["paired_differences"]["calibrated_risk_10pct_vs_v6"]
        self.assertEqual(comparison["coverage"]["independent_test_families"], 8)
        self.assertEqual(comparison["coverage"]["paired_cases"], 112)


if __name__ == "__main__":
    unittest.main()
