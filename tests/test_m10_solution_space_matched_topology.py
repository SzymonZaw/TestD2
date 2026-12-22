import unittest
from multiagent_ai.m10_solution_space_matched_topology import (
    build_matched_pair, run_benchmark)

class M10Tests(unittest.TestCase):
    def test_pair_matches_degree_worlds_and_diagnoses(self):
        pair, meta = build_matched_pair(8, 12345, .75, .5, "ambiguous", 500)
        self.assertTrue(meta["matched"], meta)
        left,right,faults,base,le,re,enum_l,enum_r,rewire=pair
        from multiagent_ai.m9_degree_sequence_matched_topology import degree_sequence
        self.assertEqual(degree_sequence(8,le),degree_sequence(8,re))
        self.assertEqual(enum_l["valid_worlds"],enum_r["valid_worlds"])
        self.assertEqual(enum_l["diagnosis_count"],enum_r["diagnosis_count"])
        self.assertEqual(base["planted_assignment"],
            tuple(base["planted_assignment"]))

    def test_smoke_benchmark(self):
        d=run_benchmark(sizes=(6,8),families=1,seed=91,
            max_nodes=100000,bootstrap_samples=50,max_rewire_candidates=500)
        self.assertEqual(d["design"]["candidate_pairs"],8)
        self.assertTrue(d["all_statuses_match"])
        self.assertTrue(d["all_strategies_complete"])
        self.assertGreaterEqual(d["match_rate"],0.0)

if __name__=="__main__": unittest.main()
