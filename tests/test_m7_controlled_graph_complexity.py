import unittest

from multiagent_ai.m7_controlled_graph_complexity import (
    build_factor_model,
    enumerate_diagnoses,
    make_graph,
    min_fill_width,
    run_benchmark,
    symbolic_diagnosis,
)


class M7ControlledGraphComplexityTests(unittest.TestCase):
    def test_topologies_hold_node_and_factor_counts_fixed(self):
        for n in (8, 12, 16):
            band = make_graph(n, "bandwidth2", 7)
            random_graph = make_graph(n, "random_fixed_m", 7)
            self.assertEqual(len(band), 2 * n - 3)
            self.assertEqual(len(random_graph), 2 * n - 3)
            self.assertEqual(len(set(band)), len(band))
            self.assertEqual(len(set(random_graph)), len(random_graph))

    def test_band_graph_has_lower_min_fill_width_than_seeded_random(self):
        n = 16
        band = min_fill_width(n, make_graph(n, "bandwidth2", 11))
        random_graph = min_fill_width(n, make_graph(n, "random_fixed_m", 11))
        self.assertLess(band, random_graph)

    def test_identified_and_ambiguous_regimes(self):
        for topology in ("bandwidth2", "random_fixed_m"):
            csp_i, faults_i, _ = build_factor_model(
                8, topology, 22, regime="identified"
            )
            csp_a, faults_a, _ = build_factor_model(
                8, topology, 23, regime="ambiguous"
            )
            self.assertEqual(enumerate_diagnoses(csp_i, faults_i)["status"], "IDENTIFIED")
            self.assertEqual(enumerate_diagnoses(csp_a, faults_a)["status"], "AMBIGUOUS")

    def test_symbolic_matches_enumeration(self):
        csp, faults, _ = build_factor_model(
            10, "random_fixed_m", 31, tightness=0.75, fault_fraction=0.5,
            regime="ambiguous",
        )
        enum = enumerate_diagnoses(csp, faults)
        symbolic = symbolic_diagnosis(csp, faults, max_nodes=100_000)
        self.assertEqual(enum["status"], symbolic["status"])

    def test_node_budget_exhaustion_returns_unknown(self):
        csp, faults, _ = build_factor_model(
            12, "random_fixed_m", 32, regime="ambiguous"
        )
        result = symbolic_diagnosis(csp, faults, max_nodes=1)
        self.assertEqual(result["status"], "UNKNOWN")

    def test_benchmark_factorial_design_and_metrics(self):
        result = run_benchmark(
            sizes=(6, 8), topologies=("bandwidth2", "random_fixed_m"),
            tightnesses=(0.5,), fault_fractions=(0.25,), families=2,
            seed=99, max_nodes=100_000,
        )
        self.assertEqual(len(result["rows"]), 8)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_symbolic_complete"])
        self.assertIn("bandwidth2_n8", result["group_summaries"])
        self.assertIn("random_fixed_m_n8", result["group_summaries"])


if __name__ == "__main__":
    unittest.main()
