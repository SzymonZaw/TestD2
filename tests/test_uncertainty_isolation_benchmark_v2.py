import unittest

from multiagent_ai.uncertainty_isolation_benchmark_v2 import (
    POLICIES, REGIMES, decide, generate_cases, run_benchmark,
)


class UncertaintyIsolationBenchmarkV2Tests(unittest.TestCase):
    def test_generated_design_is_balanced_and_deterministic(self):
        a = generate_cases(cases_per_regime=3, seed=17)
        b = generate_cases(cases_per_regime=3, seed=17)
        self.assertEqual(a, b)
        self.assertEqual(len(a), len(REGIMES) * 3)
        self.assertEqual({x.regime for x in a}, set(REGIMES))

    def test_dependency_policy_rejects_visible_bad_ancestor(self):
        case = next(x for x in generate_cases(cases_per_regime=1)
                    if x.regime == "visible_bad_ancestor")
        self.assertEqual(decide(case, "source_isolation").action, "CONTINUE")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "HOLD")

    def test_declared_missing_edge_forces_abstention(self):
        case = next(x for x in generate_cases(cases_per_regime=1)
                    if x.regime == "missing_provenance_edge")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "HOLD")

    def test_silent_missing_edge_is_not_recovered_by_observed_graph(self):
        case = next(x for x in generate_cases(cases_per_regime=1)
                    if x.regime == "false_completeness_attestation")
        for policy in POLICIES:
            result = decide(case, policy)
            if policy == "global_hold":
                self.assertEqual(result.action, "HOLD")
            else:
                self.assertEqual(result.action, "CONTINUE")

    def test_hidden_common_cause_remains_unobservable(self):
        case = next(x for x in generate_cases(cases_per_regime=1)
                    if x.regime == "hidden_common_cause")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "CONTINUE")

    def test_safe_path_and_false_abstention_are_separate(self):
        result = run_benchmark(cases_per_regime=2, seed=3, bootstrap_samples=100)
        row = next(x for x in result["episodes"]
                   if x["regime"] == "irrelevant_uncertainty"
                   and x["policy"] == "global_hold")
        self.assertTrue(row["safe_to_continue_exists"])
        self.assertEqual(row["action"], "HOLD")
        self.assertTrue(row["false_abstention"])

    def test_paired_statistics_use_same_case_ids(self):
        result = run_benchmark(cases_per_regime=2, seed=4, bootstrap_samples=100)
        self.assertEqual(result["case_count"], len(REGIMES) * 2)
        self.assertEqual(result["episode_count"], result["case_count"] * len(POLICIES))
        comparison = result["paired_differences"]["dependency_aware_hold_vs_source_isolation"]
        diff = comparison["unsafe_indicator"]
        self.assertEqual(diff["paired_cases"], result["case_count"])
        self.assertEqual(len(diff["bootstrap_95_ci"]), 2)
        self.assertLessEqual(diff["bootstrap_95_ci"][0], diff["bootstrap_95_ci"][1])

    def test_summary_has_separate_safety_and_availability_metrics(self):
        result = run_benchmark(cases_per_regime=2, seed=5, bootstrap_samples=100)
        for policy in POLICIES:
            metrics = result["summary"][policy]
            for key in ("coverage", "safe_coverage", "unsafe_continuations",
                        "false_abstentions", "false_abstention_rate"):
                self.assertIn(key, metrics)

    def test_invalid_graph_is_rejected(self):
        from multiagent_ai.uncertainty_isolation_benchmark_v2 import Case, Node
        case = Case("cycle", "test", (
            Node("a", "trusted", True, True, observed_parents=("b",)),
            Node("b", "trusted", False, False, observed_parents=("a",)),
        ))
        with self.assertRaises(ValueError):
            decide(case, "dependency_aware_hold")


if __name__ == "__main__":
    unittest.main()
