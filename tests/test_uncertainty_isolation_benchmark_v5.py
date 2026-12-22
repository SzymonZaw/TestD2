import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
from multiagent_ai.uncertainty_isolation_benchmark_v5 import (
    POLICIES, decide, run_benchmark,
)


class SelectiveAttestationV5Tests(unittest.TestCase):
    def test_no_attestation_and_no_contradiction_falls_back(self):
        case = Case("clean-unattested", "f1", 0.0, 0.0, (
            Node("root", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertEqual(decide(case, "selective_attestation"), ("CONTINUE", ("evidence",)))

    def test_contradicted_path_is_rejected(self):
        case = Case("contradicted", "f1", 0.2, 1.0, (
            Node("root", (), (), "invalid", "trusted", False, False, "valid"),
            Node("evidence", ("root",), (), "trusted", "trusted", True, True, "invalid"),
        ), False)
        self.assertEqual(decide(case, "selective_attestation")[0], "HOLD")

    def test_verified_alternative_survives_contradicted_path(self):
        case = Case("alternative", "f1", 0.2, 1.0, (
            Node("bad-root", (), (), "invalid", "trusted", False, False, "valid"),
            Node("bad-evidence", ("bad-root",), (), "trusted", "trusted", True, True, "invalid"),
            Node("good-root", (), (), "trusted", "trusted", False, True, "valid"),
            Node("good-evidence", ("good-root",), ("good-root",), "trusted", "trusted", True, True, "valid"),
        ), False)
        self.assertEqual(decide(case, "selective_attestation"), ("CONTINUE", ("good-evidence",)))

    def test_unverified_alternative_not_enough_after_contradiction(self):
        case = Case("unverified-alternative", "f1", 0.2, 0.5, (
            Node("bad-root", (), (), "invalid", "trusted", False, False, "valid"),
            Node("bad-evidence", ("bad-root",), (), "trusted", "trusted", True, True, "invalid"),
            Node("other-root", (), (), "trusted", "trusted", False, True, "unavailable"),
            Node("other-evidence", ("other-root",), ("other-root",), "trusted", "trusted", True, True, "unavailable"),
        ), False)
        self.assertEqual(decide(case, "selective_attestation")[0], "HOLD")

    def test_hidden_common_cause_remains_unobservable(self):
        case = Case("latent", "f1", 0.0, 1.0, (
            Node("root", (), (), "trusted", "trusted", False, True, "valid"),
            Node("evidence", ("root",), ("root",), "trusted", "trusted", True, True, "valid"),
        ), True)
        action, selected = decide(case, "selective_attestation")
        self.assertEqual(action, "CONTINUE")
        self.assertTrue(selected)

    def test_factorial_metrics_and_cluster_intervals(self):
        d = run_benchmark(families=10, seed=23, bootstrap_samples=100)
        self.assertEqual(d["case_count"], 100)
        self.assertEqual(d["episode_count"], 500)
        self.assertEqual(len(d["factorial_results"]), 10)
        p = d["paired_differences"]["selective_attestation_vs_dependency_aware_hold"]["unsafe"]
        self.assertEqual(p["independent_families"], 10)
        self.assertEqual(p["paired_cases"], 100)
        self.assertIn("family_cluster_bootstrap_95_ci", p)
        self.assertIn("oracle_upper_bound", d["summary"])


if __name__ == "__main__":
    unittest.main()
