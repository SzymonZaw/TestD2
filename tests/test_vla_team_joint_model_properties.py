import itertools
import unittest

from vla_team.joint_experiment import JointExperimentConfig, _build_models


class JointModelPropertyTests(unittest.TestCase):
    def test_joint_likelihood_marginalizes_to_observation_likelihood(self):
        joint_model, marginal_model, _ = _build_models(JointExperimentConfig(n_robots=3))
        for hypothesis_id, joint_distribution in joint_model.likelihoods.items():
            marginal_distribution = marginal_model.likelihoods[hypothesis_id]
            reconstructed = {}
            for (observation_trace, _availability_trace), probability in joint_distribution.items():
                reconstructed[observation_trace] = reconstructed.get(observation_trace, 0.0) + probability
            self.assertEqual(set(reconstructed), set(marginal_distribution))
            for trace, probability in reconstructed.items():
                self.assertAlmostEqual(probability, marginal_distribution[trace], places=12)
            self.assertAlmostEqual(sum(joint_distribution.values()), 1.0, places=12)

    def test_exchangeable_prior_preserves_marginals_and_pairwise_correlation(self):
        p, rho, n = 0.23, 0.65, 4
        _, _, priors = _build_models(JointExperimentConfig(
            n_robots=n, marginal_error_probability=p, correlation=rho
        ))
        patterns = {
            tuple(char == "1" for char in hypothesis_id.split(":", 1)[1]): weight
            for hypothesis_id, weight in priors.items()
        }
        for robot in range(n):
            marginal = sum(weight for pattern, weight in patterns.items() if pattern[robot])
            self.assertAlmostEqual(marginal, p, places=12)
        for left, right in itertools.combinations(range(n), 2):
            joint = sum(
                weight for pattern, weight in patterns.items()
                if pattern[left] and pattern[right]
            )
            correlation = (joint - p * p) / (p * (1.0 - p))
            self.assertAlmostEqual(correlation, rho, places=12)

    def test_boundary_marginals_are_valid(self):
        for p in (0.0, 1.0):
            for rho in (0.0, 0.5, 1.0):
                joint, marginal, priors = _build_models(JointExperimentConfig(
                    n_robots=2, marginal_error_probability=p, correlation=rho
                ))
                self.assertAlmostEqual(sum(priors.values()), 1.0)
                for distribution in joint.likelihoods.values():
                    self.assertAlmostEqual(sum(distribution.values()), 1.0)
                for distribution in marginal.likelihoods.values():
                    self.assertAlmostEqual(sum(distribution.values()), 1.0)


if __name__ == "__main__":
    unittest.main()
