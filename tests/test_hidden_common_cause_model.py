import unittest

from multiagent_ai.hidden_common_cause_model import (
    diagnose,
    diagnose_after_lineage_query,
    m1_worlds,
    source_lineage_query,
)


class HiddenCommonCauseModelTests(unittest.TestCase):
    def setUp(self):
        self.worlds = m1_worlds()
        self.trace = self.worlds[0].observed_trace

    def test_two_worlds_have_identical_observations(self):
        self.assertEqual(self.worlds[0].observed_trace, self.worlds[1].observed_trace)
        self.assertNotEqual(self.worlds[0].fault_set, self.worlds[1].fault_set)

    def test_passive_observation_is_ambiguous(self):
        result = diagnose(self.worlds, self.trace, hypothesis_class_complete=True)
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual(len(result.possible_fault_sets), 2)
        self.assertEqual(set(result.compatible_world_ids),
                         {"shared_root", "independent_roots"})

    def test_single_candidate_without_completeness_is_unknown(self):
        result = diagnose(self.worlds[:1], self.trace, hypothesis_class_complete=False)
        self.assertEqual(result.status, "UNKNOWN")
        self.assertEqual(result.possible_fault_sets, ())

    def test_trusted_lineage_query_identifies_fault_set(self):
        query = source_lineage_query(self.worlds[0], trusted=True)
        result = diagnose_after_lineage_query(
            self.worlds, self.trace, query, hypothesis_class_complete=True
        )
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.possible_fault_sets, (("f_shared_source",),))

    def test_untrusted_lineage_query_does_not_identify(self):
        query = source_lineage_query(self.worlds[0], trusted=False)
        result = diagnose_after_lineage_query(
            self.worlds, self.trace, query, hypothesis_class_complete=True
        )
        self.assertEqual(result.status, "UNKNOWN")

    def test_empty_certified_hypothesis_class_is_model_violation(self):
        result = diagnose(self.worlds, ("unmatched",), hypothesis_class_complete=True)
        self.assertEqual(result.status, "MODEL_VIOLATION")


if __name__ == "__main__":
    unittest.main()
