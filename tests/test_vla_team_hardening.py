import math
import random
import unittest

from vla_team.correlation import sample_correlated_errors
from vla_team.domain import FailureLabel, FailureStage, ObservationEvent
from vla_team.statistics import estimate_error_dependence


class DomainContractTests(unittest.TestCase):
    def test_valid_failure_label(self):
        label = FailureLabel(FailureStage.SEMANTIC, True, "r1", "shared-camera", True)
        self.assertTrue(label.unsafe)

    def test_unsafe_requires_failure(self):
        with self.assertRaises(ValueError):
            FailureLabel(FailureStage.PERCEPTION, False, unsafe=True)

    def test_observation_requires_finite_nonnegative_timestamp(self):
        with self.assertRaises(ValueError):
            ObservationEvent("e1", "r1", math.nan, "camera")
        with self.assertRaises(ValueError):
            ObservationEvent("e1", "r1", -1, "camera")


class DependenceStatisticsTests(unittest.TestCase):
    def test_empirical_statistics_recover_marginals_and_dependence(self):
        rng = random.Random(20261212)
        patterns = [sample_correlated_errors(3, 0.25, 0.7, rng) for _ in range(30000)]
        result = estimate_error_dependence(patterns)
        for rate in result["marginal_error_rates"]:
            self.assertAlmostEqual(rate, 0.25, delta=0.012)
        for pair in result["pairwise_correlations"]:
            self.assertAlmostEqual(pair["correlation"], 0.7, delta=0.025)
        self.assertAlmostEqual(result["all_robot_error_rate"], 0.25 * (0.7 + 0.3 * 0.25**2), delta=0.012)

    def test_constant_columns_have_undefined_correlation(self):
        result = estimate_error_dependence([(False, True), (False, True), (False, True)])
        self.assertIsNone(result["pairwise_correlations"][0]["correlation"])
        self.assertIsNone(result["pairwise_correlation_matrix"][0][0])

    def test_rejects_ragged_or_non_boolean_patterns(self):
        with self.assertRaises(ValueError):
            estimate_error_dependence([(True, False), (False,)])
        with self.assertRaises(ValueError):
            estimate_error_dependence([(1, False), (False, True)])


if __name__ == "__main__":
    unittest.main()
