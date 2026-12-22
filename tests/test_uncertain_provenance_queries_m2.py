import unittest
from multiagent_ai.uncertain_provenance_queries_m2 import (
    _batch, complete_channel, correlated_registry_channel, diagnose,
    false_edge_channel, incomplete_channel, m2_worlds,
    naive_exact_lineage_diagnosis, unmodelled_channel,
)

class UncertainProvenanceQueriesM2Tests(unittest.TestCase):
    def setUp(self):
        self.worlds = m2_worlds()
        self.shared, self.independent = self.worlds
        self.trace = self.shared.observed_trace
        self.report = self.shared.true_edges

    def test_complete_query_identifies(self):
        r = diagnose(self.worlds, self.trace, _batch(self.report), complete_channel())
        self.assertEqual(r.status, "IDENTIFIED")
        self.assertEqual(r.possible_fault_sets, (("f_shared_source",),))

    def test_incomplete_query_preserves_ambiguity(self):
        r = diagnose(self.worlds, self.trace, _batch(()), incomplete_channel())
        self.assertEqual(r.status, "AMBIGUOUS")
        self.assertEqual(len(r.possible_fault_sets), 2)

    def test_false_edge_prevents_robust_identification(self):
        r = diagnose(self.worlds, self.trace, _batch(self.report), false_edge_channel())
        self.assertEqual(r.status, "AMBIGUOUS")
        self.assertEqual(set(r.compatible_world_ids),
                         {"shared_root", "independent_roots"})

    def test_naive_baseline_false_identifies_under_false_edge(self):
        naive = naive_exact_lineage_diagnosis(self.worlds, self.trace, self.report)
        robust = diagnose(self.worlds, self.trace, _batch(self.report), false_edge_channel())
        self.assertEqual(naive.status, "IDENTIFIED")
        self.assertEqual(naive.compatible_world_ids, ("shared_root",))
        self.assertEqual(robust.status, "AMBIGUOUS")

    def test_correlated_repeated_queries_do_not_break_ambiguity(self):
        r = diagnose(self.worlds, self.trace,
                     _batch(self.report, self.report), correlated_registry_channel())
        self.assertEqual(r.status, "AMBIGUOUS")
        self.assertEqual(len(r.compatible_world_ids), 2)

    def test_uncertified_channel_returns_unknown(self):
        r = diagnose(self.worlds, self.trace, _batch(self.report), unmodelled_channel())
        self.assertEqual(r.status, "UNKNOWN")

    def test_no_jointly_compatible_world_is_model_violation(self):
        r = diagnose(self.worlds, self.trace, _batch((("X", "D_A"),)), complete_channel())
        self.assertEqual(r.status, "MODEL_VIOLATION")

if __name__ == "__main__":
    unittest.main()
