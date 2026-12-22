import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
from multiagent_ai.uncertainty_isolation_benchmark_v6 import (
    POLICIES, decide, run_benchmark,
)


class PathwiseSelectiveAttestationV6Tests(unittest.TestCase):
    def test_independent_contradiction_does_not_veto_unverified_alternative(self):
        case = Case("independent", "f1", 0.1, 0.0, (
            Node("bad-root", (), (), "invalid", "invalid", False, False, "invalid"),
            Node("bad-evidence", ("bad-root",), ("bad-root",), "trusted", "trusted", True, False, "valid"),
            Node("good-root", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("good-evidence", ("good-root",), ("good-root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertEqual(decide(case, "selective_attestation_v5")[0], "HOLD")
        self.assertEqual(decide(case, "selective_pathwise_v6"), ("CONTINUE", ("good-evidence",)))

    def test_shared_contradicted_ancestor_rejects_all_dependent_paths(self):
        case = Case("shared", "f1", 0.1, 1.0, (
            Node("bad-root", (), (), "invalid", "invalid", False, False, "invalid"),
            Node("evidence-a", ("bad-root",), ("bad-root",), "trusted", "trusted", True, True, "valid"),
            Node("evidence-b", ("bad-root",), ("bad-root",), "trusted", "trusted", True, True, "valid"),
        ), False)
        self.assertEqual(decide(case, "selective_pathwise_v6"), ("HOLD", ()))

    def test_unknown_status_is_not_treated_as_missing_attestation(self):
        case = Case("unknown", "f1", 0.1, 0.0, (
            Node("root", (), (), "trusted", "unknown", False, True, "unavailable"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertEqual(decide(case, "selective_pathwise_v6")[0], "HOLD")

    def test_multiple_independent_unverified_paths_can_continue(self):
        case = Case("two-unverified", "f1", 0.0, 0.0, (
            Node("root-a", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("evidence-a", ("root-a",), ("root-a",), "trusted", "trusted", True, True, "unavailable"),
            Node("root-b", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("evidence-b", ("root-b",), ("root-b",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertEqual(decide(case, "selective_pathwise_v6"),
                         ("CONTINUE", ("evidence-a", "evidence-b")))

    def test_hidden_common_cause_is_not_inferred_from_source_ids(self):
        case = Case("latent", "f1", 0.0, 1.0, (
            Node("root-a", (), (), "trusted", "trusted", False, True, "valid"),
            Node("evidence-a", ("root-a",), ("root-a",), "trusted", "trusted", True, True, "valid"),
            Node("root-b", (), (), "trusted", "trusted", False, True, "valid"),
            Node("evidence-b", ("root-b",), ("root-b",), "trusted", "trusted", True, True, "valid"),
        ), True)
        action, selected = decide(case, "selective_pathwise_v6")
        self.assertEqual(action, "CONTINUE")
        self.assertEqual(len(selected), 2)

    def test_factorial_benchmark_and_cluster_bootstrap(self):
        result = run_benchmark(families=8, seed=19, bootstrap_samples=100)
        self.assertEqual(result["base_case_count"], 80)
        self.assertEqual(result["structural_case_count"], 32)
        self.assertEqual(result["case_count"], 112)
        self.assertEqual(result["episode_count"], 112 * len(POLICIES))
        paired = result["paired_differences"]["selective_pathwise_v6_vs_selective_attestation_v5"]["unsafe"]
        self.assertEqual(paired["paired_cases"], 112)
        self.assertEqual(paired["independent_families"], 8)
        self.assertIn("family_cluster_bootstrap_95_ci", paired)
        self.assertEqual(result["scenario_results"]["independent-conflict"]["selective_pathwise_v6"]["unsafe_continuations"], 0)
        self.assertEqual(result["scenario_results"]["shared-conflict"]["selective_pathwise_v6"]["coverage"], 0.0)


if __name__ == "__main__":
    unittest.main()
