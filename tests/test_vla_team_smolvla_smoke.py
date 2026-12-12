import unittest
from types import SimpleNamespace

from vla_team.smolvla_smoke import observation_from_lerobot_frame, _dataset_action_audit


class SmolVLASmokeTests(unittest.TestCase):
    def test_builds_observation_and_keeps_raw_features(self):
        image = object()
        frame = {
            "task": "Pick up the block",
            "observation.images.front": image,
            "observation.state": [0.0, 1.0],
        }
        obs = observation_from_lerobot_frame(frame, "ep-0", "robot-0", 0)
        self.assertEqual(obs.instruction, "Pick up the block")
        self.assertIs(obs.observation["observation.images.front"], image)
        self.assertEqual(obs.observation["observation.state"], [0.0, 1.0])

    def test_action_audit_aligns_named_dataset_channels_and_both_model_outputs(self):
        dataset = SimpleNamespace(meta=SimpleNamespace(
            info={"features": {"action": {"names": ["joint_a", "joint_b"]}}},
            stats={"action": {
                "min": [-1.0, -2.0], "max": [1.0, 2.0],
                "mean": [0.0, 0.0], "std": [0.5, 1.0],
            }},
        ))
        adapter = SimpleNamespace(
            config=SimpleNamespace(normalization_mapping={"ACTION": "MEAN_STD"}),
            last_action_diagnostics={
                "model_raw_output": [0.1, 0.2], "model_raw_shape": "1x2",
                "postprocessed_output": [0.3, 0.4], "postprocessed_shape": "1x2",
                "postprocessor_class": "FakePipeline", "postprocessor_steps": ["Unnormalizer"],
                "postprocessor_action_stats": {"mean": [0.0, 0.0], "std": [0.5, 1.0]},
            },
        )
        audit = _dataset_action_audit(
            dataset, {"action": [0.5, 1.5]}, adapter
        )
        self.assertEqual(audit["channels"][0]["dataset_feature_name"], "joint_a")
        self.assertEqual(audit["channels"][1]["dataset_reference_value"], 1.5)
        self.assertEqual(audit["model_raw_output"]["values"], [0.1, 0.2])
        self.assertEqual(audit["postprocessed_output"]["values"], [0.3, 0.4])
        self.assertTrue(audit["postprocessor"]["dataset_stats_comparison"]["mean"]["matches_dataset_within_1e-6"])
        self.assertTrue(audit["postprocessor"]["dataset_stats_comparison"]["std"]["matches_dataset_within_1e-6"])
        self.assertIn("not_established", audit["comparability"])

    def test_accepts_singleton_task_sequence(self):
        obs = observation_from_lerobot_frame(
            {"task": ["Move to target"], "state": [0.0]}, "ep", "r", 1
        )
        self.assertEqual(obs.instruction, "Move to target")

    def test_rejects_missing_or_ambiguous_task(self):
        for frame in ({}, {"task": ["a", "b"]}, {"task": ""}):
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    observation_from_lerobot_frame(frame, "ep", "r", 0)


if __name__ == "__main__":
    unittest.main()
