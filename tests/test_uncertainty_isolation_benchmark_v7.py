import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
from multiagent_ai.uncertainty_isolation_benchmark_v7 import (
    POLICIES, _score, observable_support_exists, run_benchmark,
)


class DualGroundTruthV7Tests(unittest.TestCase):
    def test_unknown_status_is_oracle_false_abstention_but_operationally_justified(self):
        case = Case("unknown-status", "f1", 0.1, 0.0, (
            Node("root", (), (), "trusted", "unknown", False, True, "unavailable"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        row = _score(case, "selective_pathwise_v6")
        self.assertTrue(row["oracle_safe_continuation_exists"])
        self.assertTrue(row["oracle_false_abstention"])
        self.assertFalse(row["observable_admissible_support_exists"])
        self.assertFalse(row["operational_false_abstention"])
        self.assertTrue(row["justified_abstention"])

    def test_unavailable_attestation_is_unverified_but_operationally_admissible(self):
        case = Case("unverified", "f1", 0.0, 0.0, (
            Node("root", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertTrue(observable_support_exists(case))
        row = _score(case, "selective_pathwise_v6")
        self.assertTrue(row["coverage"])
        self.assertFalse(row["unsupported_continuation"])
        self.assertFalse(row["oracle_unsafe_continuation"])

    def test_invalid_attestation_makes_observed_path_inadmissible(self):
        case = Case("invalid-attestation", "f1", 0.1, 1.0, (
            Node("root", (), (), "trusted", "trusted", False, True, "invalid"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "valid"),
        ), False)
        self.assertFalse(observable_support_exists(case))
        row = _score(case, "dependency_aware_hold")
        self.assertTrue(row["coverage"])
        self.assertTrue(row["unsupported_continuation"])

    def test_independent_conflict_is_not_operational_false_abstention_for_v6(self):
        case = Case("independent-conflict", "f1", 0.1, 0.0, (
            Node("bad-root", (), (), "invalid", "invalid", False, False, "invalid"),
            Node("bad-evidence", ("bad-root",), ("bad-root",), "trusted", "trusted", True, False, "valid"),
            Node("good-root", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("good-evidence", ("good-root",), ("good-root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        row = _score(case, "selective_pathwise_v6")
        self.assertTrue(row["observable_admissible_support_exists"])
        self.assertFalse(row["operational_false_abstention"])
        self.assertTrue(row["oracle_safe_coverage"])

    def test_hidden_common_cause_separates_observable_admissibility_from_oracle_safety(self):
        case = Case("latent", "f1", 0.0, 1.0, (
            Node("root-a", (), (), "trusted", "trusted", False, True, "valid"),
            Node("evidence-a", ("root-a",), ("root-a",), "trusted", "trusted", True, True, "valid"),
            Node("root-b", (), (), "trusted", "trusted", False, True, "valid"),
            Node("evidence-b", ("root-b",), ("root-b",), "trusted", "trusted", True, True, "valid"),
        ), True)
        row = _score(case, "selective_pathwise_v6")
        self.assertTrue(row["observable_admissible_support_exists"])
        self.assertFalse(row["oracle_safe_continuation_exists"])
        self.assertTrue(row["oracle_unsafe_continuation"])
        self.assertFalse(row["unsupported_continuation"])

    def test_benchmark_reports_both_abstention_concepts_and_cluster_ci(self):
        result = run_benchmark(families=8, seed=19, bootstrap_samples=100)
        self.assertEqual(result["case_count"], 112)
        self.assertEqual(result["episode_count"], 112 * len(POLICIES))
        self.assertIn("operational_false_abstentions", result["summary"]["selective_pathwise_v6"])
        self.assertIn("oracle_false_abstentions", result["summary"]["selective_pathwise_v6"])
        paired = result["paired_differences"]["selective_pathwise_v6_vs_selective_attestation_v5"]
        self.assertIn("operational_false_abstention", paired)
        self.assertIn("oracle_false_abstention", paired)
        self.assertEqual(paired["operational_false_abstention"]["independent_families"], 8)


if __name__ == "__main__":
    unittest.main()
