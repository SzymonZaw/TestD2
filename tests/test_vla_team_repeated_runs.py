import unittest

from vla_team.joint_experiment import JointExperimentConfig
from vla_team.repeated_runs import run_repeated_joint_experiment


class RepeatedRunsTests(unittest.TestCase):
    def test_repeated_runner_is_deterministic_and_reports_seed_level_ci(self):
        config = JointExperimentConfig(episodes=80, n_robots=2, seed=1)
        first = run_repeated_joint_experiment(config, [11, 12, 13], bootstrap_samples=200)
        second = run_repeated_joint_experiment(config, [11, 12, 13], bootstrap_samples=200)
        self.assertEqual(first, second)
        self.assertEqual(first["replicates"], 3)
        self.assertEqual(first["independent_seeds"], [11, 12, 13])
        for summary in first["summary"].values():
            self.assertEqual(len(summary["bootstrap_ci"]), 2)
            self.assertEqual(len(summary["per_seed"]), 3)

    def test_rejects_non_unique_or_insufficient_seeds(self):
        config = JointExperimentConfig(episodes=10, n_robots=2)
        with self.assertRaises(ValueError):
            run_repeated_joint_experiment(config, [1])
        with self.assertRaises(ValueError):
            run_repeated_joint_experiment(config, [1, 1])

    def test_equal_dropout_has_zero_score_deltas_for_each_seed(self):
        config = JointExperimentConfig(
            episodes=100, n_robots=2, nominal_dropout_probability=0.2,
            faulty_dropout_probability=0.2,
        )
        result = run_repeated_joint_experiment(config, [4, 5], bootstrap_samples=100)
        for run in result["runs"]:
            self.assertAlmostEqual(run["joint_minus_marginal"]["negative_log_likelihood"], 0.0, places=12)
            self.assertAlmostEqual(run["joint_minus_marginal"]["multiclass_brier_score"], 0.0, places=12)


if __name__ == "__main__":
    unittest.main()
