import unittest

from vla_team.diagnosability import (
    DiagnosisStatus, FailureHypothesis, HypothesisKind, HypothesisModel,
    diagnose_trace, evaluate_set_valued_diagnoses,
    identifiable_within_horizon, observational_equivalence_classes,
)


class DiagnosabilityTests(unittest.TestCase):
    def setUp(self):
        self.trace_local = ((True, False, False),)
        self.trace_shared = ((True, True, True),)
        self.model = HypothesisModel(
            hypotheses=(
                FailureHypothesis("nominal", HypothesisKind.NOMINAL),
                FailureHypothesis("local_r1", HypothesisKind.FAULT_LOCAL, ("r1",)),
                FailureHypothesis("local_r2", HypothesisKind.FAULT_LOCAL, ("r2",)),
                FailureHypothesis("common_camera", HypothesisKind.COMMON_CAUSE),
            ),
            allowed_traces={
                "nominal": frozenset({((False, False, False),)}),
                "local_r1": frozenset({self.trace_local}),
                # Same signature: cause cannot be attributed from these observations.
                "local_r2": frozenset({self.trace_local}),
                "common_camera": frozenset({self.trace_shared}),
            },
        )

    def test_indistinguishable_causes_return_set_not_guess(self):
        result = diagnose_trace(self.trace_local, self.model)
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(result.candidate_hypothesis_ids, ("local_r1", "local_r2"))
        self.assertIsNone(result.identified_hypothesis_id)

    def test_unique_signature_identifies_hypothesis(self):
        result = diagnose_trace(self.trace_shared, self.model)
        self.assertEqual(result.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.identified_hypothesis_id, "common_camera")

    def test_unmodelled_signature_returns_unknown(self):
        result = diagnose_trace(((False, True, False),), self.model)
        self.assertEqual(result.status, DiagnosisStatus.UNKNOWN)
        self.assertEqual(result.candidate_hypothesis_ids, ())

    def test_equivalence_and_horizon_identifiability(self):
        self.assertIn(("local_r1", "local_r2"), observational_equivalence_classes(self.model))
        self.assertFalse(identifiable_within_horizon(self.model, "local_r1"))
        self.assertTrue(identifiable_within_horizon(self.model, "common_camera"))

    def test_multiple_time_steps_can_separate_hypotheses(self):
        model = HypothesisModel(
            hypotheses=(
                FailureHypothesis("cause_a", HypothesisKind.FAULT_LOCAL, ("r1",)),
                FailureHypothesis("cause_b", HypothesisKind.FAULT_LOCAL, ("r2",)),
            ),
            allowed_traces={
                "cause_a": frozenset({((True, False), (True, False))}),
                "cause_b": frozenset({((True, False), (False, True))}),
            },
        )
        result = diagnose_trace(((True, False), (True, False)), model)
        self.assertEqual(result.status, DiagnosisStatus.IDENTIFIED)
        self.assertTrue(identifiable_within_horizon(model, "cause_a"))

    def test_set_valued_metrics_do_not_count_ambiguity_as_false_attribution(self):
        ambiguous = diagnose_trace(self.trace_local, self.model)
        identified = diagnose_trace(self.trace_shared, self.model)
        unknown = diagnose_trace(((False, True, False),), self.model)
        metrics = evaluate_set_valued_diagnoses(
            ["local_r1", "common_camera", "unknown_out_of_model"],
            [ambiguous, identified, unknown],
        )
        self.assertEqual(metrics["false_attributions"], 0)
        self.assertEqual(metrics["unknown_recall"], 1.0)
        self.assertAlmostEqual(metrics["set_valued_coverage"], 2 / 3)
        self.assertAlmostEqual(metrics["identified_fraction"], 1 / 3)

    def test_rejects_malformed_trace_and_model(self):
        with self.assertRaises(ValueError):
            diagnose_trace(((1, False),), self.model)
        with self.assertRaises(ValueError):
            HypothesisModel((), {})


if __name__ == "__main__":
    unittest.main()
