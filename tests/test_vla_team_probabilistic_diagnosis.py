import random
import unittest

from vla_team.diagnosability import DiagnosisStatus
from vla_team.probabilistic_diagnosis import (
    ProbabilisticHypothesisModel, apply_message_dropout, diagnose_probabilistic,
)


class ProbabilisticDiagnosisTests(unittest.TestCase):
    def setUp(self):
        self.model = ProbabilisticHypothesisModel(
            likelihoods={
                "local_r1": {
                    ((True, False, False),): 0.8,
                    ((False, False, False),): 0.2,
                },
                "common": {
                    ((True, True, True),): 0.9,
                    ((False, False, False),): 0.1,
                },
            },
            priors={"local_r1": 0.5, "common": 0.5},
        )

    def test_exact_observation_updates_posterior(self):
        result = diagnose_probabilistic(((True, False, False),), self.model)
        self.assertEqual(result.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.candidate_hypothesis_ids, ("local_r1",))
        self.assertAlmostEqual(result.posterior["local_r1"], 1.0)

    def test_missing_messages_are_marginalized_not_negative(self):
        result = diagnose_probabilistic(((True, None, None),), self.model)
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertAlmostEqual(result.posterior["local_r1"], 0.8 / 1.7)
        self.assertAlmostEqual(result.posterior["common"], 0.9 / 1.7)

    def test_all_messages_missing_preserves_prior(self):
        result = diagnose_probabilistic(((None, None, None),), self.model)
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertAlmostEqual(result.posterior["local_r1"], 0.5)
        self.assertAlmostEqual(result.posterior["common"], 0.5)

    def test_zero_likelihood_returns_unknown(self):
        result = diagnose_probabilistic(((False, True, False),), self.model)
        self.assertEqual(result.status, DiagnosisStatus.UNKNOWN)
        self.assertEqual(result.candidate_hypothesis_ids, ())

    def test_dropout_is_reproducible_and_explicit(self):
        trace = ((True, False, True),)
        a = apply_message_dropout(trace, 0.5, random.Random(12))
        b = apply_message_dropout(trace, 0.5, random.Random(12))
        self.assertEqual(a, b)
        self.assertTrue(any(value is None for value in a[0]))

    def test_rejects_invalid_probabilities_and_shapes(self):
        with self.assertRaises(ValueError):
            diagnose_probabilistic(((True, False),), self.model)
        with self.assertRaises(ValueError):
            diagnose_probabilistic(((True, False, False),), self.model, 0)
        with self.assertRaises(ValueError):
            ProbabilisticHypothesisModel(
                likelihoods={"h": {((True, False),): 0.7}},
                priors={"h": 1.0},
            )


if __name__ == "__main__":
    unittest.main()
