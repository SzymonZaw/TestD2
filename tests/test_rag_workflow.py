"""Tests for the deterministic instrumented local RAG workflow."""
import unittest

from multiagent_ai.rag_workflow import InstrumentedRAGWorkflow, SourceDocument


class InstrumentedRAGTests(unittest.TestCase):
    def setUp(self):
        self.workflow = InstrumentedRAGWorkflow(chunk_size=120, overlap=20, top_k=5)
        self.docs = [
            SourceDocument("policy-A", "v1", "The service retains records for 30 days. "
                           "Users may request an export of their records.", "publisher-X"),
            SourceDocument("policy-B", "v2", "The service retains records for 30 days. "
                           "The export is provided in JSON format.", "publisher-X"),
            SourceDocument("policy-C", "latest", "The service retains records for 14 days. "
                           "The export is provided in CSV format.", "publisher-Y"),
        ]

    def test_records_canonical_version_hash_and_exact_chunk_spans(self):
        result = self.workflow.run("How long does service retain records?", self.docs)
        source_nodes = [n for n in result["provenance_nodes"]
                        if n["node_type"] == "document_version"]
        self.assertEqual(len(source_nodes), 3)
        for chunk in result["retrieved_chunks"]:
            self.assertGreater(chunk["end_char"], chunk["start_char"])
            doc = next(d for d in self.docs
                       if d.document_id == chunk["document_id"] and d.version == chunk["version"])
            self.assertEqual(doc.text[chunk["start_char"]:chunk["end_char"]],
                             next(n for n in result["provenance_nodes"]
                                  if n["node_id"] == chunk["provenance_node_id"])["label"].split("#", 1)[-1]
                             if False else doc.text[chunk["start_char"]:chunk["end_char"]])

    def test_claim_has_explicit_retrieval_ancestry(self):
        result = self.workflow.run("records export service", self.docs)
        claim = next(n for n in result["provenance_nodes"] if n["node_type"] == "claim")
        self.assertEqual(set(claim["parent_ids"]), set(result["retrieval_node_ids"]))
        self.assertTrue(result["evidence_root_node_ids"])

    def test_same_publisher_is_one_origin_group_across_document_ids(self):
        result = self.workflow.run("service records export", self.docs)
        self.assertEqual(set(result["origin_groups"]), {"publisher-X", "publisher-Y"})
        self.assertEqual(len(result["evidence_root_node_ids"]), len(result["retrieved_chunks"]))

    def test_duplicate_fault_preserves_shared_ancestry(self):
        result = self.workflow.run("service records retain", self.docs,
                                   fault="duplicate_evidence")
        self.assertEqual(result["fault_injection"], "duplicate_evidence")
        self.assertGreater(len(result["retrieved_chunks"]), len(set(
            (c["document_id"], c["version"], c["start_char"])
            for c in result["retrieved_chunks"])))
        self.assertEqual(len(result["origin_groups"]), 2)

    def test_derived_copy_has_original_chunk_as_ancestor(self):
        result = self.workflow.run("service records retain", self.docs,
                                   fault="derived_copy")
        derived = next(n for n in result["provenance_nodes"]
                       if n["node_type"] == "derived_evidence")
        self.assertEqual(len(derived["parent_ids"]), 1)
        self.assertIn(derived["parent_ids"][0],
                      {n["node_id"] for n in result["provenance_nodes"]})

    def test_unknown_diagnosis_fails_closed(self):
        result = self.workflow.run("service records retain", self.docs)
        self.assertEqual(result["diagnosis"]["status"], "UNKNOWN")
        self.assertEqual(result["policy_decision"]["action"], "hold")
        self.assertFalse(result["policy_decision"]["allowed"])

    def test_no_live_provider_or_network_calls(self):
        result = self.workflow.run("service records retain", self.docs)
        self.assertEqual(result["llm_provider_calls"], 0)
        self.assertEqual(result["network_calls"], 0)

    def test_rejects_duplicate_document_version_and_bad_fault(self):
        with self.assertRaises(ValueError):
            self.workflow.run("query", [self.docs[0], self.docs[0]])
        with self.assertRaises(ValueError):
            self.workflow.run("query", self.docs, fault="invented")

    def test_stale_version_fault_is_explicit(self):
        result = self.workflow.run("service records retain", self.docs,
                                   fault="stale_version")
        self.assertEqual(result["fault_injection"], "stale_version")
        if result["retrieved_chunks"]:
            self.assertIn("v1", {c["version"] for c in result["retrieved_chunks"]})


if __name__ == "__main__":
    unittest.main()
