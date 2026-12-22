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

    def test_pairwise_csp_matches_enumerator_for_every_pair(self):
        from multiagent_ai.m16_provenance_identifiability import compare_pair_methods
        for topology in TOPOLOGIES:
            with self.subTest(topology=topology):
                x=generate_instance(8,3,2,topology,31,10)
                rows=compare_pair_methods(x)
                self.assertEqual(len(rows),x.n*(x.n-1)//2)
                self.assertTrue(all(row["status_match"] for row in rows))
                self.assertTrue(all(row["csp_complete"] for row in rows))

    def test_pairwise_csp_witnesses_satisfy_all_constraints(self):
        from multiagent_ai.m16_provenance_identifiability import diagnose_pair_csp
        x=generate_instance(8,3,2,"grid",13,10)
        result=diagnose_pair_csp(x,0,4)
        self.assertEqual(result.status,"AMBIGUOUS")
        for witness in (result.witness_equal,result.witness_different):
            self.assertIsNotNone(witness)
            for c in x.constraints:
                self.assertEqual((witness[c.target]-witness[c.source])%x.domain_size,c.delta)
        self.assertEqual(result.witness_equal[0],result.witness_equal[4])
        self.assertNotEqual(result.witness_different[0],result.witness_different[4])

    def test_pairwise_csp_budget_exhaustion_is_unknown(self):
        from multiagent_ai.m16_provenance_identifiability import diagnose_pair_csp
        x=generate_instance(8,3,2,"path",17)
        result=diagnose_pair_csp(x,0,4,max_nodes=1)
        self.assertEqual(result.status,"UNKNOWN")
        self.assertFalse(result.complete)

    def test_pairwise_csp_reports_forced_same_and_different(self):
        from multiagent_ai.m16_provenance_identifiability import diagnose_pair_csp
        x=generate_instance(8,3,2,"path",17)
        same=diagnose_pair_csp(x,0,1)
        different=diagnose_pair_csp(x,0,2)
        self.assertIn(same.status,("COMMON_CAUSE","DISTINCT_CAUSES"))
        self.assertIn(different.status,("COMMON_CAUSE","DISTINCT_CAUSES"))
        self.assertNotEqual(same.status,"UNKNOWN")
        self.assertNotEqual(different.status,"UNKNOWN")

    def test_m162_smoke_agrees(self):
        from multiagent_ai.m16_provenance_identifiability import run_m162_smoke
        result=run_m162_smoke()
        self.assertTrue(result["all_statuses_match"])

    def test_m163_scaling_smoke_matches_reference(self):
        from multiagent_ai.m16_provenance_identifiability import run_m163_scaling
        result=run_m163_scaling(repeats=1, max_worlds=1000, smoke=True)
        self.assertEqual(result["completed_instances"],3)
        self.assertEqual(result["skipped_instances"],0)
        self.assertEqual(result["pair_count"],5)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_csp_complete"])
        for case in result["cases"]:
            self.assertGreater(case["expected_solution_count"],0)
            for pair in case["pairs"]:
                self.assertGreaterEqual(pair["enumeration_median_seconds"],0)
                self.assertGreaterEqual(pair["csp_median_seconds"],0)
                self.assertGreaterEqual(pair["enumeration_peak_bytes"],0)
                self.assertGreaterEqual(pair["csp_peak_bytes"],0)

    def test_m163_scaling_respects_world_limit(self):
        from multiagent_ai.m16_provenance_identifiability import run_m163_scaling
        result=run_m163_scaling(repeats=1, max_worlds=1, smoke=True)
        self.assertEqual(result["completed_instances"],0)
        self.assertEqual(result["skipped_instances"],3)
        self.assertEqual(result["pair_count"],0)

if __name__=="__main__": unittest.main()
