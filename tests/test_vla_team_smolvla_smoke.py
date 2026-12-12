import unittest

from vla_team.smolvla_smoke import observation_from_lerobot_frame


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
