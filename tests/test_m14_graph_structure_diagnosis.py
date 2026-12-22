import unittest
from multiagent_ai.m14_graph_structure_diagnosis import graph_edges,min_fill_width,make_family,run_benchmark
from multiagent_ai.m12_robust_channel_diagnosis import robust_diagnose

class M14Tests(unittest.TestCase):
    def test_topologies_connected(self):
        for topology in ("path","cycle","ladder","grid","random_connected"):
            edges=graph_edges(topology,8,17); seen={0}; changed=True
            while changed:
                changed=False
                for a,b in edges:
                    if a in seen and b not in seen: seen.add(b); changed=True
                    if b in seen and a not in seen: seen.add(a); changed=True
            self.assertEqual(len(seen),8,topology)
    def test_width_nonnegative(self):
        for t in ("path","cycle","ladder","grid","random_connected"):
            self.assertGreaterEqual(min_fill_width(8,graph_edges(t,8,3)),1)
    def test_identified_and_ambiguous(self):
        self.assertEqual(robust_diagnose(make_family(3,8,"cycle","identified",0),"00").status,"IDENTIFIED")
        self.assertEqual(robust_diagnose(make_family(3,8,"cycle","ambiguous",0),"00").status,"AMBIGUOUS")
    def test_smoke_matches_reference(self):
        d=run_benchmark((2,3),(4,6),("path","cycle","ladder","grid","random_connected"),2,100000,100000)
        self.assertGreater(d["cases"],0)
        self.assertEqual(d["status_match_rate"],1.0)
        self.assertEqual(d["expected_match_rate"],1.0)
        self.assertEqual(d["symbolic_unknown_cases"],0)
        self.assertEqual(d["enumeration_unknown_cases"],0)
if __name__=="__main__": unittest.main()
