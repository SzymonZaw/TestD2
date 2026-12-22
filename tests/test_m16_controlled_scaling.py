import unittest

from multiagent_ai.m16_uncertain_provenance import generate_uncertain_instance
from multiagent_ai.m16_controlled_scaling import (
    enumerate_worlds_backtracking, run_m166, _sample_pairs, _edge_count,
)


class M16ControlledScalingTests(unittest.TestCase):
    def test_backtracking_enumerator_returns_only_satisfying_worlds(self):
        instance = generate_uncertain_instance(
            n=6, domain_size=3, topology="path",
            relation_density=0.35, seed=16601,
        )
        worlds, nodes, complete = enumerate_worlds_backtracking(
            instance, max_worlds=10000, max_nodes=100000
        )
        self.assertTrue(complete)
        self.assertGreater(nodes, 0)
        self.assertGreater(len(worlds), 0)
        for assignment in worlds:
            for u, v, allowed in instance.edges:
                self.assertIn((assignment[u], assignment[v]), allowed)

    def test_enumerator_cap_never_returns_partial_worlds_as_exact(self):
        instance = generate_uncertain_instance(
            n=8, domain_size=3, topology="path",
            relation_density=0.7, seed=16602,
        )
        worlds, _, complete = enumerate_worlds_backtracking(
            instance, max_worlds=1, max_nodes=100000
        )
        if not complete:
            self.assertIsNone(worlds)

    def test_sparse_edge_count_respects_topology_minimum(self):
        self.assertEqual(_edge_count(8, "sparse", "path"), 7)
        self.assertEqual(_edge_count(8, "sparse", "random_connected"), 7)
        self.assertEqual(_edge_count(8, "sparse", "cycle"), 8)

    def test_sample_is_deterministic_and_bounded(self):
        instance = generate_uncertain_instance(
            n=10, domain_size=3, topology="cycle",
            relation_density=0.4, seed=16603,
        )
        a = _sample_pairs(instance, 12)
        b = _sample_pairs(instance, 12)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 12)
        self.assertEqual(len(set(a)), 12)

    def test_smoke_checks_controlled_families(self):
        result = run_m166(
            seeds=2, repeats=1, max_worlds=10000,
            max_enum_nodes=100000, max_csp_nodes=10000, smoke=True,
        )
        self.assertEqual(result["planned_instances"], 4)
        self.assertEqual(result["completed_instances"], 4)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_csp_complete"])


if __name__ == "__main__":
    unittest.main()
