import unittest
from multiagent_ai.formal_model_v04 import (
    World, diagnose_exact, diagnose_overapprox,
)

class FormalModelV04Tests(unittest.TestCase):
    def setUp(self):
        self.shared = World("shared", "o", frozenset({"f_shared"}))
        self.independent = World("independent", "o", frozenset({"f_A", "f_B"}))

    def test_exact_unique_identification(self):
        r = diagnose_exact((self.shared,), "o")
        self.assertEqual(r.status, "IDENTIFIED")
        self.assertEqual(r.fault_set, ("f_shared",))

    def test_exact_ambiguity_has_two_witnesses(self):
        r = diagnose_exact((self.shared, self.independent), "o")
        self.assertEqual(r.status, "AMBIGUOUS")
        self.assertEqual(set(r.witness_world_ids), {"shared", "independent"})

    def test_exact_empty_is_model_violation(self):
        self.assertEqual(diagnose_exact((self.shared,), "other").status,
                         "MODEL_VIOLATION")

    def test_no_coverage_certificate_is_unknown(self):
        r = diagnose_overapprox((self.shared,), "o", coverage_certified=False,
                                feasible_witness_ids=("shared",))
        self.assertEqual(r.status, "UNKNOWN")

    def test_unique_overapprox_without_feasible_witness_is_unknown(self):
        r = diagnose_overapprox((self.shared,), "o", coverage_certified=True)
        self.assertEqual(r.status, "UNKNOWN")

    def test_unique_overapprox_with_feasible_witness_identifies(self):
        r = diagnose_overapprox((self.shared,), "o", coverage_certified=True,
                                feasible_witness_ids=("shared",))
        self.assertEqual(r.status, "IDENTIFIED")

    def test_multiple_overapprox_diagnoses_without_witness_is_unknown(self):
        r = diagnose_overapprox((self.shared, self.independent), "o",
                                coverage_certified=True,
                                feasible_witness_ids=("shared",))
        self.assertEqual(r.status, "UNKNOWN")

    def test_two_feasible_different_fault_witnesses_are_ambiguous(self):
        r = diagnose_overapprox((self.shared, self.independent), "o",
                                coverage_certified=True,
                                feasible_witness_ids=("shared", "independent"))
        self.assertEqual(r.status, "AMBIGUOUS")

    def test_certified_empty_overapprox_is_model_violation(self):
        r = diagnose_overapprox((), "o", coverage_certified=True)
        self.assertEqual(r.status, "MODEL_VIOLATION")

if __name__ == "__main__":
    unittest.main()
