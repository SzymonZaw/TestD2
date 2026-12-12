import unittest

from vla_team.feature_temporal import (
    TemporalPerceptionSample, fit_temporal_perception_profile,
)


def sample(episode, step, current, previous):
    return TemporalPerceptionSample(episode, "robot-1", step, tuple(current), tuple(previous))


class TemporalPerceptionProfileTests(unittest.TestCase):
    def setUp(self):
        rows = [
            sample("e1", 1, (0.10, 0.20), (0.09, 0.19)),
            sample("e1", 2, (0.11, 0.21), (0.10, 0.20)),
            sample("e2", 1, (0.09, 0.19), (0.10, 0.20)),
            sample("e2", 2, (0.10, 0.20), (0.09, 0.19)),
        ]
        self.profile = fit_temporal_perception_profile(
            rows, feature_extractor_id="frozen-encoder@sha256:test"
        )

    def test_nominal_transition_scores_below_large_feature_and_temporal_shift(self):
        nominal = self.profile.score(
            episode_id="test-a", robot_id="robot-1", step_index=1,
            features=(0.10, 0.20), previous_features=(0.09, 0.19),
            feature_extractor_id="frozen-encoder@sha256:test",
        )
        shifted = self.profile.score(
            episode_id="test-b", robot_id="robot-1", step_index=1,
            features=(0.90, 0.95), previous_features=(0.10, 0.20),
            feature_extractor_id="frozen-encoder@sha256:test",
        )
        self.assertLess(nominal.score, 0.2)
        self.assertEqual(shifted.score, 1.0)
        self.assertGreater(shifted.feature_deviation, 0.9)
        self.assertGreater(shifted.temporal_innovation, 0.9)

    def test_rejects_extractor_mismatch(self):
        with self.assertRaises(ValueError):
            self.profile.score(
                episode_id="x", robot_id="r", step_index=0,
                features=(0.1, 0.2), previous_features=(0.0, 0.1),
                feature_extractor_id="different-encoder",
            )

    def test_rejects_dimension_mismatch_and_non_finite_features(self):
        with self.assertRaises(ValueError):
            self.profile.score(
                episode_id="x", robot_id="r", step_index=0,
                features=(0.1,), previous_features=(0.0,),
                feature_extractor_id="frozen-encoder@sha256:test",
            )
        with self.assertRaises(ValueError):
            sample("bad", 0, (float("nan"),), (0.0,))

    def test_rejects_duplicate_training_identity_and_non_training_split(self):
        row = sample("e", 0, (0.1,), (0.0,))
        with self.assertRaises(ValueError):
            fit_temporal_perception_profile(
                [row, row], feature_extractor_id="encoder-v1"
            )
        with self.assertRaises(ValueError):
            TemporalPerceptionSample(
                "e", "r", 0, (0.1,), (0.0,), split="test"
            )

    def test_requires_extractor_identity_and_multiple_episodes(self):
        rows = [
            sample("only", 0, (0.1,), (0.0,)),
            sample("only", 1, (0.2,), (0.1,)),
        ]
        with self.assertRaises(ValueError):
            fit_temporal_perception_profile(rows, feature_extractor_id="encoder-v1")


if __name__ == "__main__":
    unittest.main()
