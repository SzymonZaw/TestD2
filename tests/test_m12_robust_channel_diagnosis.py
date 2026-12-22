import unittest

from multiagent_ai.m12_robust_channel_diagnosis import (
    compile_model_family, make_synthetic_family, robust_diagnose,
    run_benchmark, self_compose_for_ambiguity,
)


class M12RobustChannelDiagnosisTests(unittest.TestCase):
    def test_shared_channel_collision_makes_diagnosis_ambiguous(self):
        result = robust_diagnose(make_synthetic_family(True, False),
                                 "agents_agree|registry_agrees")
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertTrue(result.ambiguity_left)
        self.assertTrue(result.ambiguity_right)

    def test_no_collision_identifies_shared_cause(self):
        result = robust_diagnose(make_synthetic_family(False, False),
                                 "agents_agree|registry_agrees")
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.diagnosis, "f_shared")

    def test_external_joint_check_separates_models(self):
        result = robust_diagnose(make_synthetic_family(True, True),
                                 "agents_agree|registry_agrees|external_shared")
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.diagnosis, "f_shared")

    def test_unobserved_signature_is_model_violation(self):
        result = robust_diagnose(make_synthetic_family(False, False), "impossible")
        self.assertEqual(result.status, "MODEL_VIOLATION")

    def test_budget_exhaustion_is_unknown(self):
        result = robust_diagnose(make_synthetic_family(True, False),
                                 "agents_agree|registry_agrees", max_nodes=1)
        self.assertEqual(result.status, "UNKNOWN")

    def test_compiler_uses_one_model_selector(self):
        csp = compile_model_family(make_synthetic_family(True, False))
        self.assertEqual(set(csp.domains["model"]),
                         {"shared_cause", "independent_causes"})
        self.assertIn("observation", csp.domains)
        self.assertIn("diagnosis", csp.domains)

    def test_product_shares_observation_but_duplicates_diagnosis(self):
        family = compile_model_family(make_synthetic_family(True, False))
        product = self_compose_for_ambiguity(family)
        self.assertIn("observation", product.domains)
        self.assertIn("L::diagnosis", product.domains)
        self.assertIn("R::diagnosis", product.domains)
        self.assertNotIn("L::observation", product.domains)
        self.assertNotIn("R::observation", product.domains)

    def test_joint_signature_not_independent_marginals(self):
        models = make_synthetic_family(True, False)
        result = robust_diagnose(models, "agents_agree|registry_agrees")
        self.assertEqual(result.status, "AMBIGUOUS")
        # A single vector-valued signature is used; there are no separate
        # independently sampled agent and registry response variables.
        self.assertEqual(models[0].observation_var, "joint_signature")

    def test_m12_smoke_benchmark(self):
        result = run_benchmark(families=8)
        self.assertEqual(result["episodes"], 16)
        self.assertEqual(result["status_accuracy"], 1.0)
        self.assertEqual(result["unknown_cases"], 0)


if __name__ == "__main__":
    unittest.main()
