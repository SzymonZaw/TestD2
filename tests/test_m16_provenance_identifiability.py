import unittest
from multiagent_ai.m16_provenance_identifiability import (
    TOPOLOGIES, diagnose_pair, enumerate_worlds, generate_instance, graph_edges, iter_worlds,
)

class M16GeneratorTests(unittest.TestCase):
    def test_exact_solution_count_all_topologies(self):
        for topology in TOPOLOGIES:
            with self.subTest(topology=topology):
                x=generate_instance(8,3,2,topology,19,10)
                worlds=enumerate_worlds(x)
                self.assertEqual(len(worlds),3**2)
                self.assertEqual(len(set(worlds)),3**2)

    def test_solution_count_d_to_component_count(self):
        for n,d,c in ((8,2,1),(8,3,2),(12,4,3),(16,2,2)):
            x=generate_instance(n,d,c,"path",7)
            self.assertEqual(len(enumerate_worlds(x)),d**c)

    def test_matched_topologies_hold_parameters_fixed(self):
        xs=[generate_instance(8,3,2,t,23,10) for t in TOPOLOGIES]
        self.assertEqual({x.n for x in xs},{8})
        self.assertEqual({x.edge_count for x in xs},{10})
        self.assertEqual({x.domain_size for x in xs},{3})
        self.assertEqual({x.component_count for x in xs},{2})
        self.assertEqual({x.expected_solution_count for x in xs},{9})

    def test_same_component_pair_identified(self):
        x=generate_instance(8,3,2,"cycle",2,10)
        result=diagnose_pair(x,0,1)
        self.assertIn(result.status,("COMMON_CAUSE","DISTINCT_CAUSES"))
        self.assertEqual(len(result.possible_relations),1)

    def test_cross_component_pair_ambiguous(self):
        x=generate_instance(8,3,2,"grid",2,10)
        result=diagnose_pair(x,0,4)
        self.assertEqual(result.status,"AMBIGUOUS")
        self.assertEqual(set(result.possible_relations),{"SAME_SOURCE","DIFFERENT_SOURCES"})

    def test_all_worlds_satisfy_constraints(self):
        x=generate_instance(12,4,3,"path",101)
        for world in iter_worlds(x):
            for c in x.constraints:
                self.assertEqual((world[c.target]-world[c.source])%x.domain_size,c.delta)

    def test_seed_reproducibility(self):
        a=generate_instance(8,3,2,"random_connected",55,10)
        b=generate_instance(8,3,2,"random_connected",55,10)
        self.assertEqual(a,b)

    def test_invalid_edge_count_rejected(self):
        with self.assertRaises(ValueError): graph_edges(8,"path",component_count=2,edge_count=5)
        with self.assertRaises(ValueError): graph_edges(8,"path",component_count=2,edge_count=29)

    def test_world_limit_explicit(self):
        x=generate_instance(8,4,2,"path",3)
        with self.assertRaises(ValueError): enumerate_worlds(x,max_worlds=10)

if __name__=="__main__": unittest.main()
