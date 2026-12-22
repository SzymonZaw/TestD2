import unittest

from multiagent_ai.rag_provenance_benchmark import (
    CONDITIONS, POLICIES, _episode, _lineage_root, _predict, run_benchmark,
)


class RAGProvenanceBenchmarkTests(unittest.TestCase):
    def test_frozen_corpus_has_three_distinct_source_roots(self):
        episode = _episode(1, 0, "clean")
        roots = {_lineage_root(episode["graph"], item) for item in episode["evidence"]}
        self.assertEqual(len(roots), 3)

    def test_duplicate_and_derived_documents_retain_common_ancestry(self):
        for condition in ("duplicate_copy", "derived_copy"):
            episode = _episode(2, 3, condition)
            false_evidence = [item for item in episode["evidence"]
                              if item.family == "source-C"]
            roots = {_lineage_root(episode["graph"], item) for item in false_evidence}
            self.assertEqual(len(roots), 1)
            self.assertGreater(len(false_evidence), 1)

    def test_stale_version_shares_lineage_with_current_version(self):
        episode = _episode(3, 5, "stale_version")
        false_evidence = [item for item in episode["evidence"]
                          if item.family == "source-C"]
        self.assertEqual(len(false_evidence), 2)
        self.assertEqual(len({_lineage_root(episode["graph"], item)
                              for item in false_evidence}), 1)
        self.assertEqual(len({(item.document_id, item.version)
                              for item in false_evidence}), 2)

    def test_ancestry_dedup_resists_copy_amplification(self):
        for condition in ("duplicate_copy", "derived_copy"):
            episode = _episode(7, 9, condition)
            blind, _, _ = _predict(episode, "provenance_blind")
            doc_dedup, _, _ = _predict(episode, "document_version_dedup")
            ancestry, _, _ = _predict(episode, "ancestry_root_dedup")
            self.assertEqual(blind, "14 days" if episode["truth"] == "30 days" else "30 days")
            self.assertEqual(doc_dedup, blind)
            self.assertEqual(ancestry, episode["truth"])

    def test_ancestry_dedup_collapses_stale_version_but_doc_dedup_does_not(self):
        episode = _episode(11, 12, "stale_version")
        _, _, blind_units = _predict(episode, "provenance_blind")
        _, _, doc_units = _predict(episode, "document_version_dedup")
        _, _, ancestry_units = _predict(episode, "ancestry_root_dedup")
        self.assertEqual(blind_units, 4)
        self.assertEqual(doc_units, 4)
        self.assertEqual(ancestry_units, 3)

    def test_clean_condition_policies_agree(self):
        episode = _episode(19, 21, "clean")
        predictions = {_predict(episode, policy)[0] for policy in POLICIES}
        self.assertEqual(len(predictions), 1)

    def test_benchmark_is_reproducible_paired_and_hides_truth(self):
        a = run_benchmark(episodes_per_seed=8, seed_count=2, seed_start=20)
        b = run_benchmark(episodes_per_seed=8, seed_count=2, seed_start=20)
        self.assertEqual(a, b)
        self.assertTrue(a["paired_design"])
        self.assertFalse(a["hidden_truth_exposed_to_policies"])
        self.assertEqual(a["total_paired_episodes"], 64)
        self.assertEqual(set(a["results"]), set(CONDITIONS))
        for condition in CONDITIONS:
            self.assertEqual(set(a["results"][condition]), set(POLICIES))


if __name__ == "__main__":
    unittest.main()
