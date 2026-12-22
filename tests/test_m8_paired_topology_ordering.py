import unittest

from multiagent_ai.m8_paired_topology_ordering import (
    STRATEGIES, build_paired_model, find_world, run_benchmark,
    symbolic_diagnosis,
)


class M8PairedTopologyOrderingTests(unittest.TestCase):
    def test_pair_shares_planted_assignment_and_fault_variable_ids(self):
        kwargs = dict(tightness=0.75, fault_fraction=0.5, regime="ambiguous")
        _, faults_a, a = build_paired_model(10, "bandwidth2", 123, **kwargs)
        _, faults_b, b = build_paired_model(10, "random_fixed_m", 123, **kwargs)
        self.assertEqual(a["planted_assignment"], b["planted_assignment"])
        self.assertEqual(faults_a, faults_b)
        self.assertEqual(a["n_factors"], b["n_factors"])
        self.assertNotEqual(a["factor_graph_edges"], b["factor_graph_edges"])

    def test_fault_variables_are_not_degree_selected(self):
        _, faults, _ = build_paired_model(
            12, "random_fixed_m", 9, tightness=0.5,
            fault_fraction=0.25, regime="ambiguous")
        self.assertEqual(faults, ("x0", "x1", "x2"))

    def test_all_ordering_strategies_find_same_diagnosis_status(self):
        csp, faults, _ = build_paired_model(
            8, "random_fixed_m", 77, tightness=0.75,
            fault_fraction=0.5, regime="ambiguous")
        statuses = {
            s: symbolic_diagnosis(csp, faults, s, 77, 100000)["status"]
            for s in STRATEGIES
        }
        self.assertEqual(set(statuses.values()), {"AMBIGUOUS"})

    def test_node_budget_exhaustion_is_unknown(self):
        csp, faults, _ = build_paired_model(
            12, "random_fixed_m", 78, tightness=0.5,
            fault_fraction=0.5, regime="ambiguous")
        result = symbolic_diagnosis(csp, faults, "fixed", 78, 1)
        self.assertEqual(result["status"], "UNKNOWN")

    def test_benchmark_is_paired_and_reports_all_strategies(self):
        result = run_benchmark(
            sizes=(6, 8), families=2, seed=99,
            max_nodes=100000, bootstrap_samples=50)
        self.assertEqual(result["design"]["pairs"], 16)
        self.assertEqual(result["design"]["cases"], 32)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_strategies_complete"])
        self.assertEqual(
            result["paired_topology_differences"]["n8_min_fill"]["complete_pairs"],
            8)
        self.assertIn("random_fixed", result["group_summaries"]["bandwidth2_n8"]
                      ["strategy_medians_seconds"])


if __name__ == "__main__":
    unittest.main()
