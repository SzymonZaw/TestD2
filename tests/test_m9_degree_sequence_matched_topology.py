import unittest
from multiagent_ai.m9_degree_sequence_matched_topology import (
    build_model, degree_sequence, rewire_degree_preserving, run_benchmark)

class M9Tests(unittest.TestCase):
    def test_rewire_preserves_degree_sequence(self):
        edges=tuple((i,i+1) for i in range(7))+tuple((i,i+2) for i in range(6))
        rewired, accepted, _=rewire_degree_preserving(8,edges,123)
        self.assertEqual(degree_sequence(8,edges),degree_sequence(8,rewired))
        self.assertGreaterEqual(accepted,1)

    def test_paired_models_hold_degree_and_instance_fixed(self):
        kw=dict(tightness=.75,fault_fraction=.5,regime="ambiguous")
        _,fa,a=build_model(12,"bandwidth2",123,**kw)
        _,fb,b=build_model(12,"degree_preserving_rewire",123,**kw)
        self.assertEqual(a["degree_sequence"],b["degree_sequence"])
        self.assertEqual(a["planted_assignment"],b["planted_assignment"])
        self.assertEqual(fa,fb)
        self.assertEqual(a["n_factors"],b["n_factors"])

    def test_smoke_benchmark(self):
        d=run_benchmark(sizes=(6,8),families=2,seed=91,
                        max_nodes=100000,bootstrap_samples=50)
        self.assertEqual(d["design"]["cases"],32)
        self.assertEqual(d["design"]["pairs"],16)
        self.assertTrue(d["all_statuses_match"])
        self.assertTrue(d["all_strategies_complete"])
        self.assertEqual(d["paired_topology_differences"]["n8_min_fill"]["complete_pairs"],8)

if __name__=="__main__": unittest.main()
