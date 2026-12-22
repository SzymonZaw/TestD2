import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v3 import (
    POLICIES, REGIMES, decide, generate_cases, run_benchmark,
)


class UncertaintyIsolationBenchmarkV3Tests(unittest.TestCase):
    def test_generation_is_deterministic_but_structurally_varied(self):
        a = generate_cases(cases_per_regime=40, seed=101)
        b = generate_cases(cases_per_regime=40, seed=101)
        self.assertEqual(a, b)
        for regime in REGIMES:
            subset = [c for c in a if c.regime == regime]
            self.assertGreater(len({tuple((n.status, n.supports_answer, n.answer_correct,
                                           len(n.observed_parents), len(n.true_parents),
                                           n.lineage_claim_complete) for n in c.nodes)
                                    for c in subset}), 5)

    def test_visible_bad_ancestor_separates_dependency_policy(self):
        case = next(c for c in generate_cases(cases_per_regime=2)
                    if c.regime == "visible_bad_ancestor")
        self.assertEqual(decide(case, "source_isolation").action, "CONTINUE")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "HOLD")

    def test_false_completeness_is_not_observable_to_dependency_policy(self):
        case = next(c for c in generate_cases(cases_per_regime=2)
                    if c.regime == "false_completeness_attestation")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "CONTINUE")

    def test_declared_incomplete_lineage_causes_hold(self):
        case = next(c for c in generate_cases(cases_per_regime=2)
                    if c.regime == "missing_provenance_edge")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "HOLD")

    def test_hidden_common_cause_is_not_observable(self):
        case = next(c for c in generate_cases(cases_per_regime=2)
                    if c.regime == "hidden_common_cause")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "CONTINUE")

    def test_paired_bootstrap_and_diversity_diagnostics(self):
        result = run_benchmark(cases_per_regime=25, seed=202, bootstrap_samples=100)
        self.assertEqual(result["case_count"], 25 * len(REGIMES))
        self.assertEqual(result["episode_count"], result["case_count"] * len(POLICIES))
        for regime in REGIMES:
            d = result["structural_diversity"][regime]
            self.assertGreater(d["unique_structural_fingerprints"], 1)
        comparison = result["paired_differences"]["dependency_aware_hold_vs_source_isolation"]["unsafe_indicator"]
        self.assertEqual(comparison["paired_cases"], result["case_count"])
        self.assertIn("bootstrap_95_ci_stratified_by_regime", comparison)

    def test_policy_metrics_are_separate(self):
        result = run_benchmark(cases_per_regime=10, seed=33, bootstrap_samples=100)
        for policy in POLICIES:
            self.assertIn("safe_coverage", result["summary"][policy])
            self.assertIn("false_abstentions", result["summary"][policy])

    def test_invalid_graph_is_rejected(self):
        from multiagent_ai.uncertainty_isolation_benchmark_v3 import Case, Node
        case = Case("cycle", "clean", (
            Node("a", "trusted", True, True, ("b",), ("b",)),
            Node("b", "trusted", False, True, ("a",), ("a",)),
        ))
        with self.assertRaises(ValueError):
            decide(case, "dependency_aware_hold")


if __name__ == "__main__":
    unittest.main()
