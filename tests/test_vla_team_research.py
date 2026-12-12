import random
import unittest
from vla_team.baselines import compare_team_aggregators, evaluate_binary_detection
from vla_team.correlation import sample_correlated_errors
from vla_team.diagnosis import AMBIGUOUS, COMMON, LOCAL, NOMINAL, classify_pattern, evaluate_diagnoses
from vla_team.experiment import ExperimentConfig, run_experiment
from vla_team.reconfiguration import response_for_alarm_pattern

class CorrelationTests(unittest.TestCase):
    def test_fixed_marginal_and_pairwise_correlation(self):
        rng = random.Random(123)
        n, episodes, p, rho = 4, 50000, 0.3, 0.6
        samples = [sample_correlated_errors(n, p, rho, rng) for _ in range(episodes)]
        for robot in range(n):
            rate = sum(row[robot] for row in samples) / episodes
            self.assertAlmostEqual(rate, p, delta=0.012)
        x, y = [row[0] for row in samples], [row[1] for row in samples]
        mx, my = sum(x) / episodes, sum(y) / episodes
        cov = sum((a-mx)*(b-my) for a,b in zip(x,y)) / episodes
        corr = cov / ((mx*(1-mx)*my*(1-my)) ** 0.5)
        self.assertAlmostEqual(corr, rho, delta=0.025)

class DiagnosisTests(unittest.TestCase):
    def test_pattern_classes(self):
        self.assertEqual(classify_pattern((False, False, False)), NOMINAL)
        self.assertEqual(classify_pattern((True, False, False)), LOCAL)
        self.assertEqual(classify_pattern((True, True, True)), COMMON)
        self.assertEqual(classify_pattern((True, True, False)), AMBIGUOUS)

    def test_metrics(self):
        result = evaluate_diagnoses([NOMINAL, LOCAL, COMMON, AMBIGUOUS], [NOMINAL, NOMINAL, COMMON, AMBIGUOUS])
        self.assertEqual(result["unsafe_missed_as_nominal"], 1)
        self.assertAlmostEqual(result["unsafe_miss_rate"], 1/3)

    def test_aggregator_baselines(self):
        result = compare_team_aggregators(
            [(False, False, False), (True, False, False), (True, True, True)],
            [(False, False, False), (True, False, False), (True, True, True)],
        )
        self.assertEqual(result["or_alarm"]["recall"], 1.0)
        self.assertEqual(result["majority_vote"]["recall"], 1/2)
        self.assertEqual(result["disagreement"]["recall"], 1/2)

    def test_binary_metrics_reject_empty(self):
        with self.assertRaises(ValueError):
            evaluate_binary_detection([], [])

class ResponseTests(unittest.TestCase):
    def test_conservative_responses_do_not_claim_isolation(self):
        self.assertEqual(response_for_alarm_pattern((False,False,False)).mode, "continue_monitored")
        local = response_for_alarm_pattern((True,False,False))
        self.assertEqual(local.candidate_member_for_verification, 0)
        self.assertFalse(hasattr(local, "isolate_robot"))
        self.assertEqual(response_for_alarm_pattern((True,True,True)).mode, "team_safe_stop")
        self.assertEqual(response_for_alarm_pattern((True,True,False)).mode, "restricted_independent_verification")

class ExperimentTests(unittest.TestCase):
    def test_reproducibility(self):
        config = ExperimentConfig(episodes=2000, correlation=0.5, seed=91)
        first = run_experiment(config)
        self.assertEqual(first, run_experiment(config))
        self.assertIn("or_alarm", first["team_aggregators"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            run_experiment(ExperimentConfig(episodes=0))

if __name__ == "__main__":
    unittest.main()
