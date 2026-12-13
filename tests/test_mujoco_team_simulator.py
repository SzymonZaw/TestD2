import unittest

try:
    import mujoco  # noqa: F401
    HAS_MUJOCO = True
except ImportError:
    HAS_MUJOCO = False

from vla_team.vla_interface import DeterministicStubVLA

from vla_team.mujoco_team_simulator import (
    MujocoConfig, MujocoFault, run_mujoco_team_episode,
)


@unittest.skipUnless(HAS_MUJOCO, "install requirements-simulation.txt for MuJoCo tests")
class MujocoTeamSimulatorTests(unittest.TestCase):
    def test_headless_physics_episode_and_gt_separation(self):
        result = run_mujoco_team_episode(MujocoConfig(max_steps=4), render=False)
        self.assertEqual(len(result["online"]["steps"]), 4)
        self.assertFalse(result["online"]["ground_truth_included"])
        self.assertNotIn("unsafe_proximity", result["online"]["steps"][0])
        self.assertIn("unsafe_proximity", result["ground_truth"]["steps"][0])

    def test_shared_camera_fault_is_recorded_for_all_robots(self):
        result = run_mujoco_team_episode(
            MujocoConfig(max_steps=4),
            (MujocoFault("shared_camera_dropout", 1, 2),),
            render=False,
        )
        faults = result["ground_truth"]["steps"][1]["active_faults"]
        self.assertEqual({x["robot_id"] for x in faults}, {"robot-1", "robot-2"})

    def test_local_fault_only_targets_one_robot(self):
        result = run_mujoco_team_episode(
            MujocoConfig(max_steps=4),
            (MujocoFault("local_camera_dropout", 1, 2, "robot-1"),),
            render=False,
        )
        faults = result["ground_truth"]["steps"][1]["active_faults"]
        self.assertEqual({x["robot_id"] for x in faults}, {"robot-1"})

    def test_vla_adapter_requires_real_rendered_rgb_not_headless_proxy(self):
        adapters = {
            "robot-1": DeterministicStubVLA("stub-a"),
            "robot-2": DeterministicStubVLA("stub-b"),
        }
        with self.assertRaisesRegex(ValueError, "require rendered RGB"):
            run_mujoco_team_episode(
                MujocoConfig(max_steps=2), render=False, vla_adapters=adapters
            )

    def test_rejects_invalid_fault_horizon(self):
        with self.assertRaises(ValueError):
            run_mujoco_team_episode(
                MujocoConfig(max_steps=4),
                (MujocoFault("shared_camera_dropout", 1, 4),),
                render=False,
            )


if __name__ == "__main__":
    unittest.main()
