import unittest

from multiagent_ai.m16_uncertain_provenance import (
    diagnose_uncertain_pair,
    enumerate_uncertain_worlds,
    generate_uncertain_instance,
    run_m165,
)


class M16UncertainProvenanceTests(unittest.TestCase):
    def test_planted_assignment_satisfies_every_relation(self):
        instance = generate_uncertain_instance(
            n=7, domain_size=3, topology="random_connected",
            relation_density=0.3, seed=16501, edge_count=8,
        )
        for left, right, allowed in instance.edges:
            self.assertIn((instance.planted[left], instance.planted[right]), allowed)

    def test_pair_csp_matches_exact_worlds_for_all_pairs(self):
        instance = generate_uncertain_instance(
            n=6, domain_size=3, topology="path",
            relation_density=0.35, seed=16502,
        )
        worlds = enumerate_uncertain_worlds(instance, max_worlds=10000)
        self.assertIsNotNone(worlds)
        for left in range(instance.n):
            for right in range(left + 1, instance.n):
                equal = any(w[left] == w[right] for w in worlds)
                different = any(w[left] != w[right] for w in worlds)
                expected = (
                    "AMBIGUOUS" if equal and different else
                    "COMMON_CAUSE" if equal else
                    "DISTINCT_CAUSES" if different else "MODEL_VIOLATION"
                )
                actual, _, _, _ = diagnose_uncertain_pair(
                    instance, left, right, max_nodes=10000
                )
                self.assertEqual(actual, expected)

    def test_smoke_benchmark_checks_all_pairs(self):
        result = run_m165(repeats=1, seeds=1, max_worlds=10000, smoke=True)
        self.assertEqual(result["completed_instances"], 2)
        self.assertEqual(result["skipped_instances"], 0)
        self.assertEqual(result["total_pairs"], 30)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_csp_complete"])

    def test_world_cap_skips_large_instance(self):
        result = run_m165(repeats=1, seeds=1, max_worlds=1, smoke=True)
        self.assertEqual(result["completed_instances"], 0)
        self.assertEqual(result["skipped_instances"], 2)


if __name__ == "__main__":
    unittest.main()
