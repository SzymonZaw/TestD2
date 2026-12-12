import unittest

from vla_team.action_anomaly import (
    ActionProposalSample, attach_offline_label, fit_robust_action_profile,
)
from vla_team.vla_interface import VLAActionProposal


def sample(episode, values, robot="robot-1"):
    return ActionProposalSample(
        episode_id=episode,
        robot_id=robot,
        action={"joint_a": values[0], "joint_b": values[1]},
    )


class RobustActionProfileTests(unittest.TestCase):
    def setUp(self):
        self.training = [
            sample("tr-1", (0.10, (0.0, 0.1))),
            sample("tr-2", (0.11, (0.1, 0.0))),
            sample("tr-3", (0.09, (-0.1, 0.0))),
            sample("tr-4", (0.10, (0.0, -0.1))),
            sample("tr-5", (0.12, (0.05, 0.05))),
        ]
        self.profile = fit_robust_action_profile(self.training, saturation_z=8.0)

    def test_nominal_proposal_has_low_score_and_outlier_high_score(self):
        nominal = self.profile.score_action(
            episode_id="test-1", robot_id="robot-1",
            action={"joint_a": 0.10, "joint_b": (0.0, 0.0)},
        )
        anomalous = self.profile.score_action(
            episode_id="test-2", robot_id="robot-1",
            action={"joint_a": 0.90, "joint_b": (0.0, 0.0)},
        )
        self.assertLess(nominal.score, 0.2)
        self.assertEqual(anomalous.score, 1.0)
        self.assertGreater(anomalous.channel_z_scores["joint_a"], 8.0)

    def test_scores_real_vla_action_proposal_contract(self):
        proposal = VLAActionProposal(
            episode_id="test-3",
            robot_id="robot-2",
            step_index=4,
            model_id="checkpoint-test",
            action={"joint_a": 0.10, "joint_b": (0.0, 0.0)},
        )
        result = self.profile.score_proposal(proposal)
        self.assertEqual(result.episode_id, "test-3")
        self.assertEqual(result.robot_id, "robot-2")
        self.assertGreaterEqual(result.score, 0.0)
        self.assertLessEqual(result.score, 1.0)

    def test_rejects_mismatched_action_channels_or_dimensions(self):
        with self.assertRaises(ValueError):
            self.profile.score_action(
                episode_id="x", robot_id="r",
                action={"joint_a": 0.1, "other": 0.2},
            )
        with self.assertRaises(ValueError):
            self.profile.score_action(
                episode_id="x", robot_id="r",
                action={"joint_a": 0.1, "joint_b": (0.2,)},
            )

    def test_rejects_invalid_training_split_or_duplicate_identity(self):
        with self.assertRaises(ValueError):
            ActionProposalSample("x", "r", {"a": 0.1}, split="test")
        with self.assertRaises(ValueError):
            fit_robust_action_profile([self.training[0], self.training[0]])

    def test_rejects_inconsistent_training_schema(self):
        inconsistent = self.training[:2] + [
            ActionProposalSample("tr-3", "robot-1", {"joint_a": 0.1, "other": 0.2})
        ]
        with self.assertRaises(ValueError):
            fit_robust_action_profile(inconsistent)

    def test_constant_channel_uses_positive_scale_floor(self):
        constant = [
            ActionProposalSample(f"c-{i}", "r", {"joint": 0.5})
            for i in range(3)
        ]
        profile = fit_robust_action_profile(constant, minimum_scale=0.01)
        self.assertEqual(profile.robust_scales, (0.01,))
        score = profile.score_action(
            episode_id="t", robot_id="r", action={"joint": 0.51}
        )
        self.assertAlmostEqual(score.score, 0.125)

    def test_rejects_non_finite_training_actions(self):
        with self.assertRaises(ValueError):
            ActionProposalSample("bad", "r", {"joint": float("nan")})

    def test_offline_label_is_attached_after_scoring(self):
        proposal = VLAActionProposal(
            episode_id="heldout-1", robot_id="robot-1", step_index=0,
            model_id="test-checkpoint", action={"joint_a": 0.1, "joint_b": (0.0, 0.0)},
        )
        score = self.profile.score_proposal(proposal)
        record = attach_offline_label(score, failed=False, split="calibration")
        self.assertEqual(record.episode_id, proposal.episode_id)
        self.assertEqual(record.score, score.score)
        with self.assertRaises(ValueError):
            attach_offline_label(score, failed=1, split="calibration")


if __name__ == "__main__":
    unittest.main()
