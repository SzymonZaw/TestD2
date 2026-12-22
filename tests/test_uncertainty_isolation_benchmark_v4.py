import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v4 import (
    POLICIES, CORRUPTION_LEVELS, ATTESTATION_COVERAGE_LEVELS,
    generate_cases, run_benchmark, decide,
)


class BenchmarkV4Tests(unittest.TestCase):
    def test_factorial_design_and_determinism(self):
        a = generate_cases(families=8, seed=17)
        b = generate_cases(families=8, seed=17)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 8 * len(CORRUPTION_LEVELS) * len(ATTESTATION_COVERAGE_LEVELS))
        self.assertEqual(len({c.family_id for c in a}), 8)

    def test_attestation_changes_decision_on_omitted_edge(self):
        from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
        case = Case("omitted", "f1", 0.2, 1.0, (
            Node("root", (), (), "invalid", "trusted", False, False, "valid"),
            Node("derived", ("root",), (), "trusted", "trusted", True, True, "invalid"),
        ), False)
        self.assertEqual(decide(case, "dependency_aware_hold")[0], "CONTINUE")
        self.assertEqual(decide(case, "attested_dependency_aware_hold")[0], "HOLD")

    def test_visible_bad_ancestor_is_rejected(self):
        from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
        case = Case("visible", "f1", 0.2, 1.0, (
            Node("root", (), (), "invalid", "invalid", False, False, "valid"),
            Node("derived", ("root",), ("root",), "trusted", "trusted", True, True, "valid"),
        ), False)
        self.assertEqual(decide(case, "source_isolation")[0], "CONTINUE")
        self.assertEqual(decide(case, "dependency_aware_hold")[0], "HOLD")

    def test_cluster_bootstrap_uses_families(self):
        d = run_benchmark(families=12, seed=99, bootstrap_samples=100)
        self.assertEqual(d["case_count"], 12 * 10)
        self.assertEqual(d["episode_count"], d["case_count"] * len(POLICIES))
        p = d["paired_differences"]["dependency_aware_hold_vs_source_isolation"]["unsafe"]
        self.assertEqual(p["independent_families"], 12)
        self.assertEqual(p["paired_cases"], 120)
        self.assertIn("family_cluster_bootstrap_95_ci", p)

    def test_factorial_cells_and_fingerprint_diversity(self):
        d = run_benchmark(families=10, seed=5, bootstrap_samples=100)
        self.assertEqual(len(d["factorial_results"]), 10)
        self.assertTrue(all(x["unique_graphs"] > 1 for x in d["structural_diversity"].values()))

    def test_cycle_is_rejected(self):
        from multiagent_ai.uncertainty_isolation_benchmark_v4 import Case, Node
        case = Case("cycle", "f1", 0, 0, (
            Node("a", ("b",), ("b",), "trusted", "trusted", True, True, "valid"),
            Node("b", ("a",), ("a",), "trusted", "trusted", False, True, "valid"),
        ), False)
        with self.assertRaises(ValueError):
            decide(case, "dependency_aware_hold")


if __name__ == "__main__":
    unittest.main()
