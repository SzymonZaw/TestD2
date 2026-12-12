import random
import unittest

from vla_team.diagnosability import DiagnosisStatus
from vla_team.joint_diagnosis import (
    JointHypothesisModel, diagnose_joint, sample_joint_episode,
)


class JointDiagnosisTests(unittest.TestCase):
    def test_informative_dropout_changes_posterior(self):
        # Both hypotheses produce the same received value when all messages arrive.
        # Missing robot 2 is common under a communication-coupled fault only.
        model = JointHypothesisModel(
            likelihoods={
                "nominal": {
                    (((False, False),), ((True, True),)): 1.0,
                },
                "robot2_fault": {
                    (((False, False),), ((True, False),)): 1.0,
                },
            },
            priors={"nominal": 0.5, "robot2_fault": 0.5},
        )
        result = diagnose_joint(((False, None),), model)
        self.assertEqual(result.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.candidate_hypothesis_ids, ("robot2_fault",))
        self.assertEqual(result.posterior["robot2_fault"], 1.0)

    def test_independent_dropout_does_not_identify_fault(self):
        model = JointHypothesisModel(
            likelihoods={
                "nominal": {
                    (((False, False),), ((True, False),)): 0.5,
                    (((False, False),), ((True, True),)): 0.5,
                },
                "fault": {
                    (((False, False),), ((True, False),)): 0.5,
                    (((False, False),), ((True, True),)): 0.5,
                },
            },
            priors={"nominal": 0.5, "fault": 0.5},
        )
        result = diagnose_joint(((False, None),), model)
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertAlmostEqual(result.posterior["nominal"], 0.5)
        self.assertAlmostEqual(result.posterior["fault"], 0.5)

    def test_joint_sampler_preserves_latent_truth_and_mask(self):
        model = JointHypothesisModel(
            likelihoods={
                "fault": {
                    (((True, False),), ((True, False),)): 1.0,
                },
            },
            priors={"fault": 1.0},
        )
        sample = sample_joint_episode("fault", model, random.Random(3))
        self.assertEqual(sample.latent_observations, ((True, False),))
        self.assertEqual(sample.message_available, ((True, False),))
        self.assertEqual(sample.observed_trace, ((True, None),))

    def test_rejects_malformed_joint_signature(self):
        with self.assertRaises(ValueError):
            JointHypothesisModel(
                likelihoods={"h": {(((True, False),), ((True,),)): 1.0}},
                priors={"h": 1.0},
            )


if ___name__ == "__main__":
    unittest.main()
