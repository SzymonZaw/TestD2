import random
import unittest

from multiagent_ai.m17_8_correlated_channels import (
    N_STRUCTURAL_EDGES, WORLDS, Observation, choose_exact_batch,
    choose_greedy_batch, diagnose, expected_edge_bayes_loss,
    intervention_likelihood, report_likelihood, run_benchmark,
    simulate_intervention_batch, simulate_observation,
)


class M178Tests(unittest.TestCase):
    def test_world_universe_size(self):
        self.assertEqual(len(WORLDS), 392)
        self.assertEqual(len(WORLDS[0].features), N_STRUCTURAL_EDGES)

    def test_joint_report_model_captures_shared_flip(self):
        world = WORLDS[0]
        observation = Observation(world.baseline, tuple(1-v for v in world.provenance))
        self.assertGreater(report_likelihood(world, observation, True),
                           report_likelihood(world, observation, False))

    def test_joint_intervention_model_captures_batch_dependence(self):
        world = next(w for w in WORLDS
                     if all(w.intervention_outputs[q] != w.baseline for q in (0, 1)))
        outcomes = tuple(world.intervention_outputs[q] for q in (0, 1))
        self.assertGreater(intervention_likelihood(world, (0, 1), outcomes, True),
                           intervention_likelihood(world, (0, 1), outcomes, False))

    def test_planted_world_has_positive_joint_likelihood(self):
        rng, index = random.Random(31), 117
        world = WORLDS[index]
        observation = simulate_observation(world, rng)
        potential = simulate_intervention_batch(world, rng)
        queries = (0, 3)
        diagnosis = diagnose(observation, queries, tuple(potential[q] for q in queries),
                             True, index)
        self.assertNotEqual(diagnosis.status, "MODEL_VIOLATION")
        self.assertEqual(len(diagnosis.posterior), len(WORLDS))

    def test_exact_batch_is_no_worse_than_greedy(self):
        observation = Observation(WORLDS[12].baseline, WORLDS[12].provenance)
        greedy = choose_greedy_batch(observation, 2)
        exact = choose_exact_batch(observation, 2)
        self.assertEqual(len(greedy), 2)
        self.assertEqual(len(exact), 2)
        self.assertLessEqual(expected_edge_bayes_loss(observation, exact),
                             expected_edge_bayes_loss(observation, greedy) + 1e-12)

    def test_impossible_output_is_model_violation(self):
        world = WORLDS[0]
        diagnosis = diagnose(Observation(world.baseline, world.provenance), (0,), (99,), True)
        self.assertEqual(diagnosis.status, "MODEL_VIOLATION")

    def test_small_benchmark_reports_all_comparisons(self):
        result = run_benchmark(scenario_count=2, seed=5, budget=1)
        self.assertEqual(result["world_count"], 392)
        self.assertEqual(len(result["summaries"]), 4)
        self.assertEqual(len(result["rows"]), 8)
        self.assertGreaterEqual(result["mean_greedy_optimality_gap"], 0.0)
        self.assertTrue(all(x["unknown_rate"] == 0.0 for x in result["summaries"].values()))


if __name__ == "__main__":
    unittest.main()
