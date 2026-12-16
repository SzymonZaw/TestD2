import tempfile
import unittest
from pathlib import Path

from vla_team.visual_team_simulator import (
    VisualConfig, VisualFault, run_visual_episode, write_visual_episode,
)


class VisualTeamSimulatorTests(unittest.TestCase):
    def test_online_and_ground_truth_are_separate(self):
        result = run_visual_episode()
        self.assertFalse(result["online"]["ground_truth_included"])
        self.assertNotIn("active_faults", result["online"]["steps"][5])
        self.assertIn("active_faults", result["ground_truth"]["steps"][5])

    def test_shared_occlusion_affects_both_camera_channels(self):
        result = run_visual_episode(
            VisualConfig(max_steps=10),
            (VisualFault("shared_occlusion", 2, 4),),
        )
        step = result["online"]["steps"][3]
        self.assertEqual([o["hazard_detected"] for o in step["observations"]], [False, False])
        self.assertEqual(len(result["ground_truth"]["steps"][3]["active_faults"]), 2)

    def test_local_occlusion_affects_only_target_robot(self):
        result = run_visual_episode(
            VisualConfig(max_steps=10),
            (VisualFault("local_occlusion", 2, 4, "robot-1"),),
        )
        step = result["online"]["steps"][3]
        self.assertEqual([o["hazard_detected"] for o in step["observations"]], [False, True])

    def test_writes_ppm_frames_and_separate_labels(self):
        result = run_visual_episode(VisualConfig(max_steps=2))
        with tempfile.TemporaryDirectory() as directory:
            write_visual_episode(result, directory)
            root = Path(directory)
            self.assertTrue((root / "frames/step-0000-robot-1.ppm").exists())
            self.assertTrue((root / "online.json").exists())
            self.assertTrue((root / "ground_truth.json").exists())
            self.assertTrue((root / "online.json").read_text().find('"ground_truth_included": false') >= 0)

    def test_rejects_unknown_robot(self):
        with self.assertRaises(ValueError):
            run_visual_episode(VisualConfig(max_steps=5),
                               (VisualFault("local_occlusion", 1, 2, "robot-X"),))


if __name__ == "__main__":
    unittest.main()
