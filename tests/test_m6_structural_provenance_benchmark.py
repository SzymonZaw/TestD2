import unittest

from multiagent_ai.m6_structural_provenance_benchmark import (
    build_provenance_model,
    explicit_enumeration,
    run_benchmark,
    symbolic_diagnosis,
)


class M6StructuralProvenanceTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        left = build_provenance_model(3, 12345)
        right = build_provenance_model(3, 12345)
        self.assertEqual(left.metadata, right.metadata)
        self.assertEqual(left.edges, right.edges)
        self.assertEqual(left.csp.domains, right.csp.domains)

    def test_shared_registry_edges_use_one_latent_variable(self):
        model = build_provenance_model(4, 20261222)
        for group, variable in model.group_vars:
            grouped = [edge for edge in model.edges if edge.group == group]
            self.assertGreaterEqual(len(grouped), 2)
            for edge in grouped:
                constraint = next(
                    c for c in model.csp.constraints
                    if edge.edge_id in c.variables and variable in c.variables
                )
                self.assertEqual(
                    constraint.allowed,
                    frozenset({("1", "clean"), ("0", "corrupt")}),
                )

    def test_enumeration_and_generic_symbolic_diagnosis_agree(self):
        model = build_provenance_model(1, 314159)
        enum = explicit_enumeration(model)
        symbolic = symbolic_diagnosis(model, max_nodes=100_000)
        self.assertEqual(enum["status"], symbolic["status"])
        self.assertNotEqual(symbolic["status"], "UNKNOWN")
        self.assertGreater(enum["valid_worlds"], 0)

    def test_identified_regime_is_proved_not_just_witnessed(self):
        model = build_provenance_model(2, 24680)
        enum = explicit_enumeration(model)
        symbolic = symbolic_diagnosis(model, max_nodes=100_000)
        self.assertEqual(model.metadata["regime"], "identified")
        self.assertEqual(enum["status"], "IDENTIFIED")
        self.assertEqual(symbolic["status"], "IDENTIFIED")
        self.assertEqual(enum["diagnosis_count"], 1)

    def test_node_budget_exhaustion_is_unknown(self):
        model = build_provenance_model(3, 271828)
        result = symbolic_diagnosis(model, max_nodes=1)
        self.assertEqual(result["status"], "UNKNOWN")

    def test_graph_metrics_capture_structural_complexity(self):
        narrow = build_provenance_model(1, 101)
        wider = build_provenance_model(5, 101)
        self.assertGreater(wider.metadata["node_count"], narrow.metadata["node_count"])
        self.assertGreater(wider.metadata["edge_count"], narrow.metadata["edge_count"])
        self.assertGreater(wider.metadata["variable_count"], narrow.metadata["variable_count"])
        self.assertGreaterEqual(wider.metadata["frontier_width"], 1)

    def test_benchmark_reports_equivalence_and_resource_metrics(self):
        result = run_benchmark((1, 2), families=1, seed=77, max_nodes=100_000)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_symbolic_complete"])
        self.assertEqual(len(result["rows"]), 2)
        for row in result["rows"]:
            self.assertIn("frontier_width", row)
            self.assertIn("seconds", row["enumeration"])
            self.assertIn("visited_nodes", row["symbolic"])


if __name__ == "__main__":
    unittest.main()
