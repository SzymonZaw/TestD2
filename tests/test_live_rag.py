"""Mocked tests for the provider-backed RAG workflow; no network/API key needed."""
import json
import unittest
from unittest.mock import patch

from multiagent_ai.live_rag import (
    LiveMultiAgentRAG, LiveSourceDocument, OpenAICompatibleClient, _json_object, run_live_experiment,
)


class FakeClient:
    def __init__(self, responses=None):
        self.responses = list(responses or [
            {"claims": [{"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0"]}]},
            {"verdict": "pass", "verified_claims": [
                {"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0"]}],
             "reason": "Supported by the cited passage."},
            {"answer": "Retention is 30 days.", "citations": ["chunk:0:0"], "abstain": False},
        ])
        self.calls = []

    def complete(self, *, system, user):
        self.calls.append({"system": system, "user": user})
        return {"text": json.dumps(self.responses.pop(0)), "provider": "mock",
                "model": "mock-model", "request_id": f"req-{len(self.calls)}",
                "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                "latency_seconds": 0.001}



class ProviderEnvironmentTests(unittest.TestCase):
    def test_openai_api_key_is_used_as_fallback(self):
        env = {
            "OPENAI_API_KEY": "test-openai-key",
            "RAG_LLM_MODEL": "test-model",
        }
        with patch.dict("os.environ", env, clear=True):
            client = OpenAICompatibleClient.from_env()
        self.assertEqual(client.api_key, "test-openai-key")
        self.assertEqual(client.model, "test-model")
        self.assertEqual(client.base_url, "https://api.openai.com/v1")
        self.assertEqual(client.api_mode, "responses")

    def test_adapter_specific_key_takes_precedence(self):
        env = {
            "OPENAI_API_KEY": "standard-key",
            "RAG_LLM_API_KEY": "adapter-key",
            "RAG_LLM_MODEL": "test-model",
        }
        with patch.dict("os.environ", env, clear=True):
            client = OpenAICompatibleClient.from_env()
        self.assertEqual(client.api_key, "adapter-key")

    def test_missing_api_key_has_safe_actionable_error(self):
        with patch.dict("os.environ", {"RAG_LLM_MODEL": "test-model"}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "RAG_LLM_API_KEY or OPENAI_API_KEY"):
                OpenAICompatibleClient.from_env()

    def test_recommended_model_is_default(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}, clear=True):
            client = OpenAICompatibleClient.from_env()
        self.assertEqual(client.model, "gpt-6.2-sol")

    def test_model_can_be_overridden(self):
        env = {
            "OPENAI_API_KEY": "test-key",
            "RAG_LLM_MODEL": "gpt-6.3-astra",
        }
        with patch.dict("os.environ", env, clear=True):
            client = OpenAICompatibleClient.from_env()
        self.assertEqual(client.model, "gpt-6.3-astra")


class LiveRAGTests(unittest.TestCase):
    def setUp(self):
        self.docs = [LiveSourceDocument(
            "policy", "v1", "The retention period is 30 days. Exports are in JSON.",
            "publisher-A")]

    def test_three_agent_calls_and_provenance_chain(self):
        client = FakeClient()
        result = LiveMultiAgentRAG(client, chunk_size=200).run(
            "What is the retention period?", self.docs)
        self.assertEqual(len(client.calls), 3)
        self.assertEqual(result["llm_calls"], 3)
        self.assertEqual(result["status"], "ANSWERED")
        self.assertEqual(result["citations"], ["chunk:0:0"])
        nodes = {n["node_id"]: n for n in result["provenance_nodes"]}
        self.assertEqual(nodes["agent:researcher:1"]["parent_ids"], ["retrieval:1"])
        self.assertIn("agent:researcher:1", nodes["agent:verifier:2"]["parent_ids"])
        self.assertIn("agent:verifier:2", nodes["agent:coordinator:3"]["parent_ids"])

    def test_incomplete_lineage_conservative_policy_abstains_without_calls(self):
        client = FakeClient()
        doc = LiveSourceDocument("policy", "v1", "Retention is 30 days.",
                                 None, lineage_complete=False, root_attested=False)
        result = LiveMultiAgentRAG(client).run("retention", [doc],
                                              policy="conservative_unknown")
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["llm_calls"], 0)
        self.assertEqual(client.calls, [])

    def test_visible_root_dedup_collapses_same_origin(self):
        docs = [
            LiveSourceDocument("a", "v1", "Retention is 30 days.", "same-origin"),
            LiveSourceDocument("b", "v1", "Retention is 30 days.", "same-origin"),
        ]
        client = FakeClient()
        result = LiveMultiAgentRAG(client).run("retention", docs,
                                              policy="visible_root_dedup")
        researcher_payload = json.loads(client.calls[0]["user"])
        self.assertEqual(len(researcher_payload["evidence"]), 1)
        self.assertEqual(result["status"], "ANSWERED")

    def test_unknown_roots_are_not_treated_as_distinct_roots(self):
        docs = [
            LiveSourceDocument("a", "v1", "Retention is 30 days.", None, False, False),
            LiveSourceDocument("b", "v1", "Retention is 30 days.", None, False, False),
        ]
        client = FakeClient()
        result = LiveMultiAgentRAG(client).run("retention", docs,
                                              policy="visible_root_dedup")
        payload = json.loads(client.calls[0]["user"])
        self.assertEqual(len(payload["evidence"]), 1)
        self.assertEqual(result["status"], "ANSWERED")

    def test_unverified_citations_are_removed_and_cause_abstention(self):
        client = FakeClient([
            {"claims": [{"text": "Made up", "evidence_ids": ["not-a-chunk"]}]},
            {"verdict": "pass", "verified_claims": [], "reason": "No supported claims."},
        ])
        result = LiveMultiAgentRAG(client).run("retention", self.docs)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["llm_calls"], 2)

    def test_coordinator_cannot_cite_unverified_chunk(self):
        client = FakeClient([
            {"claims": [{"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0"]}]},
            {"verdict": "pass", "verified_claims": [
                {"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0"]}]},
            {"answer": "Retention is 30 days.", "citations": ["invented"], "abstain": False},
        ])
        result = LiveMultiAgentRAG(client).run("retention", self.docs)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["answer"], "")


    def test_selected_chunk_parent_ids_keep_original_retrieval_ranks(self):
        docs = [
            LiveSourceDocument("a", "v1", "Retention is 30 days.", "origin-1"),
            LiveSourceDocument("b", "v1", "Retention is 30 days.", "origin-1"),
            LiveSourceDocument("c", "v1", "Export format is JSON.", "origin-2"),
        ]
        client = FakeClient([
            {"claims": [{"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0", "chunk:2:0"]}]},
            {"verdict": "pass", "verified_claims": [
                {"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0"]}]},
            {"answer": "Retention is 30 days.", "citations": ["chunk:0:0"], "abstain": False},
        ])
        result = LiveMultiAgentRAG(client).run("retention export", docs,
                                              policy="visible_root_dedup")
        nodes = {n["node_id"]: n for n in result["provenance_nodes"]}
        claim = nodes["claim:0"]
        self.assertEqual(set(claim["parent_ids"]), {"retrieval:1", "retrieval:3"})


    def test_responses_api_and_chat_completions_text_parsing(self):
        from multiagent_ai.live_rag import OpenAICompatibleClient
        self.assertEqual(OpenAICompatibleClient._extract_text(
            {"output_text": "{\"ok\": true}"}, "responses"), "{\"ok\": true}")
        self.assertEqual(OpenAICompatibleClient._extract_text(
            {"output": [{"content": [{"type": "output_text", "text": "part-1"}]},
                        {"content": [{"type": "output_text", "text": "part-2"}]}]},
            "responses"), "part-1\npart-2")
        self.assertEqual(OpenAICompatibleClient._extract_text(
            {"choices": [{"message": {"content": "legacy"}}]}, "chat_completions"), "legacy")

    def test_provider_rejects_plain_http_remote_endpoint(self):
        from multiagent_ai.live_rag import OpenAICompatibleClient
        with self.assertRaises(ValueError):
            OpenAICompatibleClient(base_url="http://provider.example/v1",
                                   api_key="not-a-real-key", model="model")


    def test_ancestry_root_dedup_follows_explicit_document_parent_edges(self):
        docs = [
            LiveSourceDocument("root", "1", "Retention period is 30 days.", "root-origin"),
            LiveSourceDocument("copy-a", "1", "Retention period is 14 days.", "claimed-a",
                               derived_from_ids=("root",)),
            LiveSourceDocument("copy-b", "1", "Retention period is 14 days.", "claimed-b",
                               derived_from_ids=("root",)),
        ]
        client = FakeClient()
        result = LiveMultiAgentRAG(client).run(
            "What is the retention period?", docs, policy="ancestry_root_dedup")
        self.assertEqual(len(result["selected_chunk_ids"]), 1)
        nodes = {n["node_id"]: n for n in result["provenance_nodes"]}
        self.assertEqual(nodes["doc:1"]["parent_ids"], ["doc:0"])
        self.assertEqual(nodes["doc:2"]["parent_ids"], ["doc:0"])

    def test_derived_document_requires_known_parent(self):
        docs = [LiveSourceDocument("copy", "1", "Retention period is 30 days.",
                                   "copy-root", derived_from_ids=("missing",))]
        with self.assertRaises(ValueError):
            LiveMultiAgentRAG(FakeClient()).run(
                "What is the retention period?", docs, policy="ancestry_root_dedup")


    def test_document_version_dedup_is_weaker_than_shared_root_dedup(self):
        docs = [
            LiveSourceDocument("original", "v1", "Retention period is 30 days.", "same-origin"),
            LiveSourceDocument("mirror", "v1", "Retention period is 30 days.", "same-origin"),
        ]
        by_version = LiveMultiAgentRAG(FakeClient()).run(
            "What is the retention period?", docs, policy="document_version_dedup")
        by_root = LiveMultiAgentRAG(FakeClient()).run(
            "What is the retention period?", docs, policy="visible_root_dedup")
        self.assertEqual(len(by_version["selected_chunk_ids"]), 2)
        self.assertEqual(len(by_root["selected_chunk_ids"]), 1)


    def test_ancestry_root_dedup_merges_overlapping_multi_parent_root_sets(self):
        docs = [
            LiveSourceDocument("root-a", "1", "Retention period is 30 days.", "origin-a"),
            LiveSourceDocument("root-b", "1", "Retention period is 30 days.", "origin-b"),
            LiveSourceDocument("merged", "1", "Retention period is 30 days.", "claimed-merged",
                               derived_from_ids=("root-a", "root-b")),
            LiveSourceDocument("copy-a", "1", "Retention period is 14 days.", "claimed-a",
                               derived_from_ids=("root-a",)),
            LiveSourceDocument("copy-b", "1", "Retention period is 14 days.", "claimed-b",
                               derived_from_ids=("root-b",)),
        ]
        result = LiveMultiAgentRAG(FakeClient()).run(
            "What is the retention period?", docs, policy="ancestry_root_dedup")
        self.assertEqual(len(result["selected_chunk_ids"]), 1)

    def test_json_parser_accepts_fenced_json(self):
        self.assertEqual(_json_object("```json\n{\"a\": 1}\n```"), {"a": 1})

    def test_experiment_keeps_gold_out_of_prompts_and_reports_paired_policies(self):
        import tempfile
        from pathlib import Path
        case = {
            "case_id": "case-1", "question": "What is retention?",
            "gold_answer": "Retention is 30 days.", "gold_keywords": ["30 days"],
            "documents": [{"document_id": "policy", "version": "v1",
                           "text": "Retention is 30 days.", "origin_id": "publisher",
                           "source_url": "https://example.org/policy",
                           "canonical_source_id": "POLICY-1", "source_section": "2.1"}],
        }
        with tempfile.TemporaryDirectory() as temp:
            cases = Path(temp) / "cases.jsonl"
            output = Path(temp) / "out.json"
            cases.write_text(json.dumps(case) + "\n", encoding="utf-8")
            # 3 calls per policy, with responses recreated per policy.
            class ReusableFake:
                def complete(self, *, system, user):
                    if "research agent" in system:
                        payload = {"claims": [{"text": "Retention is 30 days.",
                                               "evidence_ids": ["chunk:0:0"]}]}
                    elif "verification agent" in system:
                        payload = {"verdict": "pass", "verified_claims": [
                            {"text": "Retention is 30 days.", "evidence_ids": ["chunk:0:0"]}]}
                    else:
                        payload = {"answer": "Retention is 30 days.",
                                   "citations": ["chunk:0:0"], "abstain": False}
                    return {"text": json.dumps(payload), "provider": "mock",
                            "model": "m", "usage": {}}
            report = run_live_experiment(str(cases), str(output), client=ReusableFake(), repetitions=2)
            self.assertFalse(report["gold_labels_sent_to_llm"])
            self.assertEqual(report["repetitions"], 2)
            self.assertEqual(len(report["episodes"]), 10)
            self.assertEqual(report["summary"]["provenance_blind"]["case_repetitions"], 2)
            self.assertEqual(len(report["benchmark_sha256"]), 64)
            self.assertEqual(report["seed"], 20261222)
            doc_nodes = [n for row in report["episodes"] for n in row["provenance_nodes"]
                         if n["node_id"] == "doc:0"]
            self.assertEqual(doc_nodes[0]["attributes"]["source_url"], "https://example.org/policy")
            self.assertEqual(set(report["summary"]), {
                "provenance_blind", "document_version_dedup", "visible_root_dedup", "ancestry_root_dedup", "conservative_unknown"})
            self.assertTrue(output.exists())


if __name__ == "__main__":
    unittest.main()
