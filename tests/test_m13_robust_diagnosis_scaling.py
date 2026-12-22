import unittest

from multiagent_ai.m13_robust_diagnosis_scaling import (
    explicit_pair_enumeration, make_model_family, run_benchmark,
)


class M13RobustDiagnosisScalingTests(unittest.TestCase):
    def test_consistent_models_are_identified(self):
        models = make_model_family(4, 3, heterogeneous=False, family=0)
        result = explicit_pair_enumeration(models, "00")
        self.assertEqual(result["status"], "IDENTIFIED")
        self.assertEqual(result["world_count"], 4)

    def test_heterogeneous_models_are_ambiguous(self):
        models = make_model_family(4, 3, heterogeneous=True, family=1)
        result = explicit_pair_enumeration(models, "00")
        self.assertEqual(result["status"], "AMBIGUOUS")
        self.assertIn("witness_left", result)
        self.assertIn("witness_right", result)

    def test_chain_length_changes_model_size_not_solution_count(self):
        short = make_model_family(2, 2, heterogeneous=False)
        long = make_model_family(2, 8, heterogeneous=False)
        self.assertGreater(
            len(long[0].csp.domains), len(short[0].csp.domains)
        )
        self.assertEqual(
            explicit_pair_enumeration(short, "00")["world_count"],
            explicit_pair_enumeration(long, "00")["world_count"],
        )

    def test_benchmark_statuses_match_reference(self):
        result = run_benchmark(
            model_counts=(2, 4),
            hidden_lengths=(2, 3),
            families=2,
            max_nodes=100_000,
            enumeration_max_nodes=100_000,
        )
        self.assertEqual(result["cases"], 8)
        self.assertEqual(result["status_match_rate"], 1.0)
        self.assertEqual(result["expected_match_rate"], 1.0)
        self.assertEqual(result["self_composition_unknown_cases"], 0)
        self.assertEqual(result["enumeration_unknown_cases"], 0)


if __name__ == "__main__":
    unittest.main()
