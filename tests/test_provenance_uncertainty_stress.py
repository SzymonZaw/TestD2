import unittest

from multiagent_ai.provenance_uncertainty_stress import (
    CONDITIONS, POLICIES, _episode, _predict, run_benchmark,
)


class ProvenanceUncertaintyStressTests(unittest.TestCase):
    def test_missing_lineage_is_not_treated_as_verified_independence(self):
        episode = _episode(1, 0, "missing_edge")
        copies = [e for e in episode["evidence"] if e.evidence_id.startswith("copy-C-")]
        self.assertTrue(all(e.visible_root is None and not e.lineage_complete for e in copies))
        prediction, abstained, _ = _predict(episode, "conservative_unknown")
        self.assertIsNone(prediction)
        self.assertTrue(abstained)

    def test_missing_roots_are_not_counted_as_separate_independent_units(self):
        episode = _episode(9, 8, "missing_edge")
        _, _, units = _predict(episode, "visible_root_dedup")
        self.assertEqual(units, 3)

    def test_false_root_claims_are_untrusted(self):
        episode = _episode(2, 1, "false_root_identity")
        copies = [e for e in episode["evidence"] if e.evidence_id.startswith("copy-C-")]
        self.assertEqual(len({e.visible_root for e in copies}), 4)
        self.assertTrue(all(not e.root_attested for e in copies))
        self.assertTrue(_predict(episode, "conservative_unknown")[1])

    def test_hidden_common_ancestor_is_not_observable_to_policy(self):
        episode = _episode(3, 2, "hidden_shared_ancestor")
        self.assertTrue(episode["hidden_common_cause"])
        self.assertTrue(all(e.lineage_complete and e.root_attested for e in episode["evidence"]))
        # The visible graph merges the two correct records, but cannot reveal
        # whether this is a shared cause or simply one source copied twice.
        roots = {e.visible_root for e in episode["evidence"]}
        self.assertEqual(roots, {"origin-A", "origin-B", "origin-C"})
        self.assertFalse(_predict(episode, "conservative_unknown")[1])
        # The policy sees two complete roots agreeing on the wrong answer and
        # cannot infer their unrecorded shared cause.
        prediction, abstained, _ = _predict(episode, "visible_root_dedup")
        self.assertFalse(abstained)
        self.assertNotEqual(prediction, episode["truth"])

    def test_mixed_corruption_triggers_unknown(self):
        episode = _episode(4, 3, "mixed")
        self.assertTrue(_predict(episode, "conservative_unknown")[1])

    def test_benchmark_reproducible_paired_and_no_gold_leakage(self):
        a = run_benchmark(episodes_per_seed=8, seed_count=2, seed_start=10)
        b = run_benchmark(episodes_per_seed=8, seed_count=2, seed_start=10)
        self.assertEqual(a, b)
        self.assertTrue(a["paired_design"])
        self.assertFalse(a["hidden_truth_exposed_to_policies"])
        self.assertEqual(a["total_paired_episodes"], 64)
        self.assertEqual(set(a["results"]), set(CONDITIONS))
        for condition in CONDITIONS:
            self.assertEqual(set(a["results"][condition]), set(POLICIES))


if __name__ == "__main__":
    unittest.main()
