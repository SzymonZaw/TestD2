import unittest
from multiagent_ai.m5_scaling_benchmark import (
    explicit_enumeration, build_model, run_benchmark,
)
from multiagent_ai.m4_symbolic_diagnosis import symbolic_audit

class M5ScalingBenchmarkTests(unittest.TestCase):
    def test_explicit_world_count_doubles_per_noise_variable(self):
        self.assertEqual(explicit_enumeration(2)["world_count"], 8)
        self.assertEqual(explicit_enumeration(3)["world_count"], 16)

    def test_small_model_status_matches_symbolic_solver(self):
        enum = explicit_enumeration(3)
        symbolic = symbolic_audit(build_model(3), ((),), max_nodes=1000)
        self.assertEqual(enum["status"], symbolic.status)
        self.assertEqual(enum["world_count"], 16)
        self.assertEqual(symbolic.status, "AMBIGUOUS")
        self.assertTrue(symbolic.coverage_verified)

    def test_symbolic_search_prunes_irrelevant_noise_assignments(self):
        result = run_benchmark((1, 8, 16), max_nodes=1000)
        self.assertTrue(result["all_statuses_match"])
        for row in result["rows"]:
            # The core fault variables are decided before nuisance variables;
            # nuisance completions are pruned once the diagnosis is fixed.
            self.assertLessEqual(
                row["symbolic"]["visited_nodes"],
                2 * (row["noise_variables"] + 2) + 10,
            )

    def test_benchmark_reports_equivalence_and_resources(self):
        result = run_benchmark((1, 2), max_nodes=1000)
        self.assertTrue(result["all_statuses_match"])
        self.assertEqual(len(result["rows"]), 2)
        for row in result["rows"]:
            self.assertIn("seconds", row["enumeration"])
            self.assertIn("peak_traced_bytes", row["symbolic"])
            self.assertGreater(row["symbolic"]["visited_nodes"], 0)

if __name__ == "__main__":
    unittest.main()
