import unittest
from vla_team.joint_experiment import JointExperimentConfig
from vla_team.sensitivity import run_joint_sensitivity


class JointSensitivityTests(unittest.TestCase):
    def test_grid_is_reproducible(self):
        config = JointExperimentConfig(episodes=120, n_robots=2, seed=13)
        first = run_joint_sensitivity(config, [0.0, 0.5], [0.0, 0.3])
        self.assertEqual(first, run_joint_sensitivity(config, [0.0, 0.5], [0.0, 0.3]))
        self.assertEqual(len(first["cells"]), 4)

    def test_equal_dropout_has_no_joint_information_gain(self):
        config = JointExperimentConfig(episodes=250, n_robots=2,
            nominal_dropout_probability=0.2, seed=19)
        result = run_joint_sensitivity(config, [0.0, 0.5], [0.0])
        for cell in result["cells"]:
            self.assertAlmostEqual(cell["joint_minus_marginal_nll"], 0.0, places=12)
            self.assertAlmostEqual(cell["joint_minus_marginal_brier"], 0.0, places=12)

    def test_rejects_invalid_grid(self):
        config = JointExperimentConfig(episodes=10, n_robots=2)
        with self.assertRaises(ValueError):
            run_joint_sensitivity(config, [float("nan")], [0.1])
        with self.assertRaises(ValueError):
            run_joint_sensitivity(config, [0.1], [])


if __name__ == "__main__":
    unittest.main()
