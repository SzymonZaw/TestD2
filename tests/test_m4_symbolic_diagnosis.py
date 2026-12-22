import unittest
from multiagent_ai.m4_symbolic_diagnosis import (
    Constraint, FiniteCSP, hidden_common_channel_csp, symbolic_audit,
)

class M4SymbolicDiagnosisTests(unittest.TestCase):
    def test_complete_candidate_cover_is_ambiguous(self):
        csp = hidden_common_channel_csp()
        result = symbolic_audit(csp, (
            (("source_mode", "shared"),),
            (("source_mode", "independent"),),
        ))
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertTrue(result.coverage_verified)
        self.assertTrue(result.first_witness)
        self.assertTrue(result.alternative_witness)

    def test_omitted_common_channel_world_rejects_cover(self):
        result = symbolic_audit(hidden_common_channel_csp(),
                                ((("source_mode", "shared"),),))
        self.assertEqual(result.status, "UNKNOWN")
        self.assertFalse(result.coverage_verified)
        self.assertIn(("source_mode", "independent"),
                      result.omitted_world_witness)

    def test_single_fault_class_is_identified(self):
        csp = FiniteCSP({"x": ("a", "b")},
                        (Constraint(("x",), frozenset({("a",), ("b",)})),))
        # Both assignments have the same diagnosis in this local test CSP.
        from multiagent_ai.m4_symbolic_diagnosis import _faults
        # Use a constant-fault predicate by making source/registry dimensions fixed.
        fixed = FiniteCSP(
            {"source_mode": ("shared",), "registry": ("honest",)},
            (Constraint(("source_mode", "registry"),
                        frozenset({("shared", "honest")})),))
        result = symbolic_audit(fixed, ((),))
        self.assertEqual(result.status, "IDENTIFIED")

    def test_empty_model_is_model_violation(self):
        csp = FiniteCSP({"x": ("a", "b")},
                        (Constraint(("x",), frozenset()),))
        result = symbolic_audit(csp, ((),))
        self.assertEqual(result.status, "MODEL_VIOLATION")

    def test_node_budget_exhaustion_is_unknown(self):
        result = symbolic_audit(
            hidden_common_channel_csp(),
            ((("source_mode", "shared"),),
             (("source_mode", "independent"),)),
            max_nodes=1)
        self.assertEqual(result.status, "UNKNOWN")

    def test_correlated_repeated_reports_use_one_latent_variable(self):
        csp = hidden_common_channel_csp()
        self.assertIn("registry", csp.domains)
        self.assertNotIn("registry_call_1", csp.domains)
        self.assertNotIn("registry_call_2", csp.domains)

    def test_constraints_prune_cartesian_product(self):
        csp = hidden_common_channel_csp()
        result = csp.find()
        self.assertTrue(result.complete)
        self.assertEqual(result.assignment["source_mode"], "shared")
        self.assertEqual(result.assignment["registry"], "honest")

    def test_coverage_prunes_completed_cube_subtrees(self):
        csp = FiniteCSP(
            {
                "source_mode": ("shared", "independent"),
                "registry": ("honest", "collision"),
                "a": ("0", "1"),
                "b": ("0", "1"),
                "c": ("0", "1"),
            },
            (),
        )
        result = symbolic_audit(csp, ((),))
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertTrue(result.coverage_verified)
        # Empty cube covers the root; coverage check needs no leaf enumeration.
        self.assertLessEqual(result.visited_nodes, 20)

    def test_candidate_cubes_can_cover_without_listing_full_worlds(self):
        result = symbolic_audit(
            hidden_common_channel_csp(),
            ((("source_mode", "shared"),),
             (("source_mode", "independent"),)))
        self.assertTrue(result.coverage_verified)
        self.assertEqual(result.status, "AMBIGUOUS")

if __name__ == "__main__":
    unittest.main()
