import unittest

from multiagent_ai.uncertainty_isolation_benchmark import (
    POLICIES, decide, run_benchmark, scenarios,
)


class UncertaintyIsolationBenchmarkTests(unittest.TestCase):
    def scenario(self, case_id):
        return next(x for x in scenarios() if x.case_id == case_id)

    def test_irrelevant_uncertain_retrieval_can_be_isolated(self):
        case = self.scenario("irrelevant-uncertain-retrieval")
        self.assertEqual(decide(case, "global_hold").action, "HOLD")
        self.assertEqual(decide(case, "source_isolation").action, "CONTINUE")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "CONTINUE")

    def test_uncertain_sole_support_holds(self):
        case = self.scenario("uncertain-sole-support")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "HOLD")

    def test_dependency_aware_rejects_uncertain_ancestor(self):
        case = self.scenario("uncertain-direct-ancestor")
        self.assertEqual(decide(case, "source_isolation").action, "CONTINUE")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "HOLD")

    def test_visible_common_ancestor_is_traversed(self):
        case = self.scenario("visible-shared-ancestor")
        self.assertEqual(decide(case, "source_isolation").action, "CONTINUE")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "HOLD")

    def test_hidden_common_cause_is_not_inferred_from_visible_roots(self):
        case = self.scenario("hidden-common-cause")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "CONTINUE")

    def test_unrelated_invalid_source_can_be_isolated(self):
        case = self.scenario("irrelevant-invalid-source")
        self.assertEqual(decide(case, "global_hold").action, "HOLD")
        self.assertEqual(decide(case, "dependency_aware_hold").action, "CONTINUE")

    def test_incomplete_lineage_holds(self):
        case = self.scenario("incomplete-support-lineage")
        for policy in POLICIES:
            self.assertEqual(decide(case, policy).action, "HOLD")

    def test_cycle_is_rejected(self):
        from dataclasses import replace
        from multiagent_ai.uncertainty_isolation_benchmark import EvidenceNode, Scenario
        case = Scenario("cycle", (
            EvidenceNode("a", "trusted", True, True, parents=("b",)),
            EvidenceNode("b", "trusted", False, False, parents=("a",)),
        ))
        with self.assertRaises(ValueError):
            decide(case, "dependency_aware_hold")

    def test_summary_exposes_coverage_and_safety(self):
        result = run_benchmark()
        self.assertEqual(result["case_count"], 8)
        self.assertEqual(len(result["episodes"]), 8 * len(POLICIES))
        for policy in POLICIES:
            self.assertIn("safe_coverage", result["summary"][policy])
            self.assertIn("unsafe_continuations", result["summary"][policy])
            self.assertIn("false_abstentions", result["summary"][policy])


if __name__ == "__main__":
    unittest.main()
