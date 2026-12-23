import unittest

from multiagent_ai.m17_9_sensitivity import (
    CHANNELS, PRIORS, QUERY_BATCH, WORLDS, posterior, prior_weights,
    run_sensitivity, sample_interventions, sample_observation,
)
import random


class M179Tests(unittest.TestCase):
    def test_prior_families_are_normalized(self):
        for prior in PRIORS:
            weights = prior_weights(prior)
            self.assertEqual(len(weights), len(WORLDS))
            self.assertAlmostEqual(sum(weights), 1.0, places=12)
            self.assertTrue(all(w > 0 for w in weights))

    def test_prior_families_are_distinct(self):
        vectors = [prior_weights(p) for p in PRIORS]
        self.assertNotEqual(vectors[0], vectors[1])
        self.assertNotEqual(vectors[0], vectors[2])

    def test_posterior_normalizes_for_planted_world(self):
        rng = random.Random(23)
        idx = 117
        world = WORLDS[idx]
        spec, prior = CHANNELS[1], PRIORS[0]
        obs = sample_observation(world, spec, rng)
        outcomes_all = sample_interventions(world, spec, rng)
        outcomes = tuple(outcomes_all[q] for q in QUERY_BATCH)
        for joint in (True, False):
            p = posterior(obs, QUERY_BATCH, outcomes, spec, prior, joint)
            self.assertAlmostEqual(sum(p), 1.0, places=10)

    def test_sensitivity_grid_shape(self):
        result = run_sensitivity(replicates=1, seed=7)
        self.assertEqual(result["world_count"], 392)
        self.assertEqual(result["cell_count"], 9)
        self.assertEqual(result["sample_count"], 9)
        self.assertEqual(len(result["summaries"]), 18)
        self.assertEqual(len(result["paired_deltas"]), 9)

    def test_reproducibility(self):
        a = run_sensitivity(replicates=1, seed=99)
        b = run_sensitivity(replicates=1, seed=99)
        self.assertEqual(a["summaries"], b["summaries"])


if __name__ == "__main__":
    unittest.main()
