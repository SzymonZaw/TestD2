import unittest

from vla_team.joint_experiment import JointExperimentConfig, run_joint_experiment


class JointExperimentTests(unittest.TestCase):
    def test_reproducibility_and_report_structure(self):
        config = JointExperimentConfig(episodes=250, seed=31)
        first = run_joint_experiment(config)
        self.assertEqual(first, run_joint_experiment(config))
        self.assertIn("joint_uses_message_availability", first["diagnosis"])
        self.assertIn("marginalizes_message_availability", first["diagnosis"])
        self.assertIn("or_received_alarm", first["binary_team_detection_baselines"])

    def test_informative_dropout_can_improve_expected_diagnosis_score(self):
        config = JointExperimentConfig(
            episodes=2500,
            n_robots=3,
            marginal_error_probability=0.2,
            correlation=0.0,
            detector_sensitivity=0.9,
            detector_false_positive_rate=0.03,
            nominal_dropout_probability=0.02,
            faulty_dropout_probability=0.65,
            seed=81,
        )
        result = run_joint_experiment(config)
        joint = result["diagnosis"]["joint_posterior_scores"]["negative_log_likelihood"]
        marginal = result["diagnosis"]["marginal_posterior_scores"]["negative_log_likelihood"]
        self.assertLess(joint, marginal)

    def test_equal_dropout_likelihoods_remove_dropout_information(self):
        config = JointExperimentConfig(
            episodes=1800,
            nominal_dropout_probability=0.2,
            faulty_dropout_probability=0.2,
            seed=91,
        )
        result = run_joint_experiment(config)
        joint = result["diagnosis"]["joint_posterior_scores"]["negative_log_likelihood"]
        marginal = result["diagnosis"]["marginal_posterior_scores"]["negative_log_likelihood"]
        self.assertAlmostEqual(joint, marginal, places=12)

    def test_rejects_excessive_enumeration_size(self):
        with self.assertRaises(ValueError):
            run_joint_experiment(JointExperimentConfig(n_robots=6))

    def test_rejects_non_finite_parameters(self):
        with self.assertRaises(ValueError):
            run_joint_experiment(JointExperimentConfig(correlation=float("nan")))


if __name__ == "__main__":
    unittest.main()
