import unittest

from multiagent_ai.correlated_evidence import (
    METHODS,
    REGIMES,
    evaluate_episode,
    generate_episode,
    run_experiment,
)
import random


class CorrelatedEvidenceBenchmarkTests(unittest.TestCase):
    def test_all_regimes_preserve_the_same_marginal_accuracy_in_expectation(self):
        # Large deterministic sample: each agent's marginal is close to p in
        # every regime, even though joint dependence differs substantially.
        p = 0.8
        for regime in REGIMES:
            rng = random.Random(901)
            episodes = [
                generate_episode(
                    regime, agents=5, marginal_accuracy=p,
                    common_cause_strength=0.7, rng=rng, episode_id=i,
                )
                for i in range(12000)
            ]
            for agent in range(5):
                rate = sum(e.votes[agent] == e.truth for e in episodes) / len(episodes)
                self.assertAlmostEqual(rate, p, delta=0.025, msg=regime)

    def test_latent_common_cause_uses_distinct_source_roots(self):
        rng = random.Random(2)
        episode = generate_episode(
            "latent_common_cause", agents=4, marginal_accuracy=0.8,
            common_cause_strength=1.0, rng=rng,
        )
        self.assertEqual(len(set(episode.root_ids)), 4)
        self.assertIsNotNone(episode.latent_cause_id)
        self.assertEqual(len(set(episode.votes)), 1)

    def test_shared_root_and_derived_copy_have_explicit_lineage(self):
        rng = random.Random(5)
        shared = generate_episode(
            "shared_root", agents=4, marginal_accuracy=0.8,
            common_cause_strength=0.5, rng=rng,
        )
        derived = generate_episode(
            "derived_copy", agents=4, marginal_accuracy=0.8,
            common_cause_strength=0.5, rng=rng,
        )
        self.assertEqual(len(set(shared.root_ids)), 1)
        self.assertEqual(len(set(derived.root_ids)), 1)
        self.assertTrue(all(x is None for x in shared.derived_from))
        self.assertTrue(all(x is not None for x in derived.derived_from[1:]))

    def test_root_aware_method_avoids_counting_shared_root_repeats(self):
        rng = random.Random(12)
        episode = generate_episode(
            "shared_root", agents=5, marginal_accuracy=0.8,
            common_cause_strength=0.0, rng=rng,
        )
        naive = evaluate_episode(
            episode, "naive_independence", marginal_accuracy=0.8,
            common_cause_strength=0.0, confidence_threshold=0.9,
        )
        aware = evaluate_episode(
            episode, "source_root_aware", marginal_accuracy=0.8,
            common_cause_strength=0.0, confidence_threshold=0.9,
        )
        self.assertEqual(naive["evidence_units"], 5)
        self.assertEqual(aware["evidence_units"], 1)
        self.assertFalse(aware["acted"])

    def test_root_disjointness_does_not_detect_latent_common_cause(self):
        rng = random.Random(22)
        episode = generate_episode(
            "latent_common_cause", agents=5, marginal_accuracy=0.8,
            common_cause_strength=0.9, rng=rng,
        )
        aware = evaluate_episode(
            episode, "source_root_aware", marginal_accuracy=0.8,
            common_cause_strength=0.9, confidence_threshold=0.9,
        )
        oracle = evaluate_episode(
            episode, "dependency_oracle", marginal_accuracy=0.8,
            common_cause_strength=0.9, confidence_threshold=0.9,
        )
        self.assertEqual(aware["evidence_units"], 5)
        self.assertEqual(oracle["evidence_units"], 5)
        self.assertGreaterEqual(aware["confidence"], oracle["confidence"])

    def test_experiment_is_reproducible_and_returns_full_factorial(self):
        kwargs = dict(
            episodes=200, agents=5, marginal_accuracy=0.8,
            common_cause_strength=0.7, confidence_threshold=0.9, seed=7,
        )
        first = run_experiment(**kwargs)
        second = run_experiment(**kwargs)
        self.assertEqual(first, second)
        self.assertEqual(len(first["results"]), len(REGIMES) * len(METHODS))
        self.assertEqual(first["protocol"],
                         "matched_marginal_correlated_evidence_confidence_gate_v1")

    def test_parameter_validation(self):
        with self.assertRaises(ValueError):
            run_experiment(episodes=0)
        with self.assertRaises(ValueError):
            generate_episode(
                "unknown", agents=3, marginal_accuracy=0.8,
                common_cause_strength=0.5, rng=random.Random(1),
            )


if __name__ == "__main__":
    unittest.main()
