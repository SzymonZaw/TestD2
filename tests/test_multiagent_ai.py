import json
import os
import tempfile
import unittest
from unittest.mock import patch

from multiagent_ai.contracts import Diagnosis, ProvenanceNode
from multiagent_ai.orchestrator import AgentSpec, MultiAgentWorkflow
from multiagent_ai.provenance import ProvenanceGraph
from multiagent_ai.providers import ProviderError, ResponsesAPIProvider, build_provider
from multiagent_ai.safety import SafetySupervisor, majority_vote
from multiagent_ai.trace import HashChainedJSONLTrace


class FakeProvider:
    provider_name = "fake"
    model = "fake-model"

    def __init__(self, text):
        self.text = text

    def generate(self, *args, **kwargs):
        return {"provider": self.provider_name, "model": self.model, "text": self.text,
                "request_id": "fake-request", "usage": {"input_tokens": 1, "output_tokens": 2}}


class ProviderTests(unittest.TestCase):
    def test_build_provider_requires_model_id(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ProviderError):
                build_provider("gpt")

    def test_openai_responses_adapter_normalizes_response(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-secret"}):
            provider = build_provider("gpt", model="test-model")
            with patch("multiagent_ai.providers._post_json", return_value={
                "id": "req-1", "model": "test-model",
                "output": [{"type": "message", "content": [
                    {"type": "output_text", "text": "OK"}
                ]}],
                "usage": {"input_tokens": 3, "output_tokens": 1},
            }) as post:
                result = provider.generate("system", "user")
        self.assertIsInstance(provider, ResponsesAPIProvider)
        self.assertEqual(result["text"], "OK")
        self.assertEqual(result["usage"]["input_tokens"], 3)
        self.assertNotIn("test-secret", json.dumps(result))
        self.assertTrue(post.call_args.args[0].endswith("/responses"))

    def test_provider_factory_builds_all_five_without_network(self):
        cases = [
            ("gpt", "OPENAI_MODEL"), ("gemini", "GEMINI_MODEL"),
            ("claude", "ANTHROPIC_MODEL"), ("grok", "XAI_MODEL"),
            ("deepseek", "DEEPSEEK_MODEL"),
        ]
        for name, env in cases:
            with self.subTest(provider=name), patch.dict(os.environ, {env: "test-model"}):
                self.assertEqual(build_provider(name).model, "test-model")


class ProvenanceTests(unittest.TestCase):
    def test_parent_must_exist_and_ancestors_resolve(self):
        graph = ProvenanceGraph()
        graph.add(ProvenanceNode("s1", "source", "source"))
        graph.add(ProvenanceNode("m1", "message", "message", ("s1",)))
        graph.add(ProvenanceNode("m2", "message", "message", ("m1",)))
        self.assertEqual(graph.ancestors("m2"), {"s1", "m1"})
        with self.assertRaises(ValueError):
            graph.add(ProvenanceNode("bad", "message", "bad", ("missing",)))

    def test_duplicate_node_rejected(self):
        graph = ProvenanceGraph()
        graph.add(ProvenanceNode("s1", "source", "source"))
        with self.assertRaises(ValueError):
            graph.add(ProvenanceNode("s1", "source", "duplicate"))


class TraceTests(unittest.TestCase):
    def test_hash_chain_verifies_and_detects_tampering(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "trace.jsonl")
            trace = HashChainedJSONLTrace(path)
            trace.append({"event_type": "start", "text": "safe"})
            trace.append({"event_type": "finish", "count": 2})
            self.assertTrue(HashChainedJSONLTrace.verify(path))
            rows = open(path, encoding="utf-8").readlines()
            record = json.loads(rows[0])
            record["event"]["text"] = "tampered"
            rows[0] = json.dumps(record) + "\n"
            open(path, "w", encoding="utf-8").writelines(rows)
            self.assertFalse(HashChainedJSONLTrace.verify(path))


class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.safety = SafetySupervisor()

    def test_unknown_forces_hold(self):
        decision = self.safety.decide(Diagnosis("UNKNOWN"), "continue")
        self.assertEqual(decision.action, "hold")
        self.assertFalse(decision.allowed)

    def test_ambiguous_allows_only_refetch_or_hold(self):
        diagnosis = Diagnosis("AMBIGUOUS", ("shared_source",))
        self.assertTrue(self.safety.decide(diagnosis, "independent_refetch").allowed)
        self.assertFalse(self.safety.decide(diagnosis, "continue").allowed)

    def test_identified_without_any_evidence_forces_hold(self):
        decision = self.safety.decide(Diagnosis("IDENTIFIED", ("bad_source",)), "continue")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.action, "hold")

    def test_identified_requires_evidence(self):
        diagnosis = Diagnosis("IDENTIFIED", ("bad_source",), ("source-1",))
        decision = self.safety.decide(diagnosis, "continue", ("source-2",))
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.action, "hold")

    def test_majority_vote_tie_returns_none(self):
        self.assertIsNone(majority_vote(["A", "B"]))
        self.assertEqual(majority_vote(["A", "A", "B"]), "A")


class OrchestratorTests(unittest.TestCase):
    def test_action_parser_requires_explicit_action_line(self):
        self.assertEqual(MultiAgentWorkflow._extract_action("Do not continue; hold."), "hold")
        self.assertEqual(MultiAgentWorkflow._extract_action("Reasoning\\nACTION: independent_refetch"), "independent_refetch")

    def test_workflow_requires_five_roles(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                MultiAgentWorkflow([], HashChainedJSONLTrace(os.path.join(folder, "trace.jsonl")))

    def test_workflow_sorts_roles_so_coordinator_runs_last(self):
        roles = ["coordinator", "critic", "verifier", "analyst", "researcher"]
        agents = [AgentSpec(f"a{i}", role, FakeProvider(role)) for i, role in enumerate(roles)]
        with tempfile.TemporaryDirectory() as folder:
            workflow = MultiAgentWorkflow(agents, HashChainedJSONLTrace(os.path.join(folder, "trace.jsonl")))
            self.assertEqual([agent.role for agent in workflow.agents],
                             ["researcher", "analyst", "verifier", "critic", "coordinator"])

    def test_workflow_records_provenance_and_fails_closed(self):
        roles = ["researcher", "analyst", "verifier", "critic", "coordinator"]
        agents = [AgentSpec(f"a{i}", role, FakeProvider("proposed action: continue"))
                  for i, role in enumerate(roles)]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "trace.jsonl")
            workflow = MultiAgentWorkflow(agents, HashChainedJSONLTrace(path))
            result = workflow.run("Answer the question", {"doc-A": "source text"})
            self.assertEqual(result["diagnosis"].status, "UNKNOWN")
            self.assertEqual(result["policy_decision"].action, "hold")
            self.assertEqual(len(result["provenance"]), 6)
            self.assertTrue(HashChainedJSONLTrace.verify(path))
            second = workflow.run("Repeat task", {"doc-A": "source text"})
            self.assertNotEqual(result["run_id"], second["run_id"])
            self.assertEqual(len(second["provenance"]), 6)
            self.assertTrue(HashChainedJSONLTrace.verify(path))


if __name__ == "__main__":
    unittest.main()
