import json
import os
import tempfile
import unittest
from unittest.mock import patch

from multiagent_ai.contracts import Diagnosis, ProvenanceNode
from multiagent_ai.orchestrator import AgentSpec, MultiAgentWorkflow
from multiagent_ai.provenance import ProvenanceGraph, ProvenanceRelation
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

    def test_typed_provenance_relations_validate_endpoints_and_types(self):
        graph = ProvenanceGraph()
        graph.add(ProvenanceNode("src", "source", "document"))
        graph.add(ProvenanceNode("claim", "claim", "claim"))
        graph.add_relation(ProvenanceRelation("claim", "src", "verified_against"))
        self.assertEqual(graph.relations_to_dict(), [
            {"from_id": "claim", "to_id": "src", "relation": "verified_against"}
        ])
        with self.assertRaises(ValueError):
            graph.add_relation(ProvenanceRelation("missing", "src", "derived_from"))
        with self.assertRaises(ValueError):
            graph.add_relation(ProvenanceRelation("claim", "src", "made_up"))



class TraceElephantToolLogTests(unittest.TestCase):
    def test_exact_call_id_links_invocation_and_result_in_tool_logs(self):
        from multiagent_ai.traceelephant import extract_tool_log_events
        result = extract_tool_log_events([{
            "step_id": "s1",
            "tool_logs": [
                {"call_id": "c1", "tool_name": "search", "arguments": {"q": "x"}},
                {"call_id": "c1", "result": {"url": "https://example.org/a"}},
            ],
        }])
        self.assertEqual(result["unique_call_ids"], 1)
        self.assertEqual(len(result["exact_id_links"]), 1)
        self.assertEqual(result["exact_id_links"][0]["link_type"], "exact_tool_log_id")

    def test_no_link_from_step_proximity_or_url_overlap(self):
        from multiagent_ai.traceelephant import extract_tool_log_events
        result = extract_tool_log_events([{
            "step_id": "s1",
            "tool_logs": [
                {"tool_name": "search", "arguments": {"q": "https://example.org"}},
                {"tool_name": "browser", "result": {"url": "https://example.org"}},
            ],
        }])
        self.assertEqual(result["exact_id_links"], [])


    def test_single_record_with_arguments_and_result_is_not_a_pair(self):
        from multiagent_ai.traceelephant import extract_tool_log_events
        result = extract_tool_log_events([{
            "step_id": "s1",
            "tool_logs": [{"call_id": "c1", "arguments": {"q": "x"}, "result": "body"}],
        }])
        self.assertEqual(result["exact_id_links"], [])

    def test_nested_log_records_are_discovered(self):
        from multiagent_ai.traceelephant import extract_tool_log_events
        result = extract_tool_log_events([{
            "step_id": "s1",
            "tool_logs": {"events": [
                {"call_id": "r1", "name": "fetch", "input": "url"},
                {"request_id": "r1", "response": "body"},
            ]},
        }])
        self.assertEqual(len(result["exact_id_links"]), 1)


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

    def test_identified_with_multiple_candidates_forces_hold(self):
        diagnosis = Diagnosis("IDENTIFIED", ("cause_a", "cause_b"), ("source-1",))
        decision = self.safety.decide(diagnosis, "continue")
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.action, "hold")

    def test_no_fault_continuation_requires_independent_nominal_verification(self):
        diagnosis = Diagnosis("IDENTIFIED", ("no_fault",), ("diag-1",))
        self.assertFalse(self.safety.decide(diagnosis, "continue").allowed)
        self.assertFalse(self.safety.decide(
            diagnosis, "continue", nominal_state_verified=True,
            verification_evidence_ids=("v1", "v2"),
            verification_origin_ids=("origin-1",),
        ).allowed)
        self.assertFalse(self.safety.decide(
            diagnosis, "continue", nominal_state_verified=True,
            verification_evidence_ids=("diag-1", "v2"),
            verification_origin_ids=("origin-1", "origin-2"),
        ).allowed)
        allowed = self.safety.decide(
            diagnosis, "continue", nominal_state_verified=True,
            verification_evidence_ids=("v1", "v2"),
            verification_origin_ids=("origin-1", "origin-2"),
        )
        self.assertTrue(allowed.allowed)
        self.assertEqual(allowed.action, "continue")

    def test_independent_verification_cannot_override_fault_diagnosis(self):
        diagnosis = Diagnosis("IDENTIFIED", ("fault_a",), ("diag-1",))
        decision = self.safety.decide(
            diagnosis, "continue", nominal_state_verified=True,
            verification_evidence_ids=("v1", "v2"),
            verification_origin_ids=("origin-1", "origin-2"),
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.action, "hold")

    def test_majority_vote_tie_returns_none(self):
        self.assertIsNone(majority_vote(["A", "B"]))
        self.assertEqual(majority_vote(["A", "A", "B"]), "A")


class OrchestratorTests(unittest.TestCase):
    def test_action_parser_requires_explicit_action_line(self):
        self.assertEqual(MultiAgentWorkflow._extract_action("Do not continue; hold."), "hold")
        self.assertEqual(MultiAgentWorkflow._extract_action("Reasoning\nACTION: independent_refetch"), "independent_refetch")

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

class ProvenanceAwareDiagnosisTests(unittest.TestCase):
    def setUp(self):
        from multiagent_ai.diagnosis import FaultHypothesis
        self.FaultHypothesis = FaultHypothesis

    def test_observationally_equivalent_causes_remain_ambiguous(self):
        from multiagent_ai.diagnosis import Observation, diagnose
        observations = [
            Observation("retrieval", "poisoned", "e1", "source-A", True, True),
            Observation("claim", "false", "e2", "source-B", True, True),
        ]
        hypotheses = [
            self.FaultHypothesis("shared_upstream_source", {"retrieval": "poisoned", "claim": "false"}),
            self.FaultHypothesis("agent_transform_error", {"retrieval": "poisoned", "claim": "false"}),
        ]
        result = diagnose(observations, hypotheses)
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual(set(result.candidate_causes), {"shared_upstream_source", "agent_transform_error"})

    def test_same_origin_repeated_by_multiple_agents_is_not_independent(self):
        from multiagent_ai.diagnosis import Observation, diagnose
        observations = [
            Observation("agent_a", "bad", "e1", "same-document", True, True),
            Observation("agent_b", "bad", "e2", "same-document", True, True),
        ]
        hypotheses = [self.FaultHypothesis("bad_source", {"agent_a": "bad", "agent_b": "bad"})]
        result = diagnose(observations, hypotheses, min_independent_origins=2)
        self.assertEqual(result.status, "UNKNOWN")
        self.assertEqual(result.candidate_causes, ("bad_source",))

    def test_unique_hypothesis_with_independent_origins_is_identified(self):
        from multiagent_ai.diagnosis import Observation, diagnose
        observations = [
            Observation("source_check", "failed", "e1", "origin-A", True, True),
            Observation("independent_check", "failed", "e2", "origin-B", True, True),
        ]
        hypotheses = [
            self.FaultHypothesis("source_fault", {"source_check": "failed", "independent_check": "failed"}),
            self.FaultHypothesis("agent_fault", {"source_check": "passed", "independent_check": "failed"}),
        ]
        result = diagnose(observations, hypotheses, min_independent_origins=2)
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.candidate_causes, ("source_fault",))

    def test_unverified_origin_defaults_to_unknown(self):
        from multiagent_ai.diagnosis import Observation, diagnose
        result = diagnose(
            [Observation("a", "bad", "e1", "origin-A"),
             Observation("b", "bad", "e2", "origin-B")],
            [self.FaultHypothesis("fault", {"a": "bad", "b": "bad"})],
        )
        self.assertEqual(result.status, "UNKNOWN")

    def test_missing_observation_does_not_count_as_negative_evidence(self):
        from multiagent_ai.diagnosis import Observation, diagnose
        observations = [Observation("channel_a", "bad", "e1", "origin-A", True, True)]
        hypotheses = [
            self.FaultHypothesis("cause_a", {"channel_a": "bad", "channel_b": "bad"}),
            self.FaultHypothesis("cause_b", {"channel_a": "bad", "channel_b": "good"}),
        ]
        result = diagnose(observations, hypotheses, min_independent_origins=1)
        self.assertEqual(result.status, "AMBIGUOUS")


if __name__ == "__main__":
    unittest.main()


class ProvenanceLineageDiagnosisTests(unittest.TestCase):
    def setUp(self):
        from multiagent_ai.diagnosis import FaultHypothesis
        self.FaultHypothesis = FaultHypothesis

    @staticmethod
    def _graph(shared=True, complete=True, verified=True):
        graph = ProvenanceGraph()
        graph.add(ProvenanceNode(
            "src-a", "source", "source A", (),
            {"origin_id": "origin-A", "origin_verified": verified,
             "lineage_complete": complete},
        ))
        if not shared:
            graph.add(ProvenanceNode(
                "src-b", "source", "source B", (),
                {"origin_id": "origin-B", "origin_verified": verified,
                 "lineage_complete": complete},
            ))
        graph.add(ProvenanceNode(
            "ev-a", "observation", "evidence A", ("src-a",),
            {"lineage_complete": complete},
        ))
        graph.add(ProvenanceNode(
            "ev-b", "observation", "evidence B",
            ("src-a",) if shared else ("src-b",),
            {"lineage_complete": complete},
        ))
        return graph

    def test_two_agent_observations_with_shared_upstream_are_not_independent(self):
        from multiagent_ai.diagnosis import Observation, diagnose_with_provenance
        graph = self._graph(shared=True)
        observations = [
            Observation("a", "bad", "ev-a", "ignored"),
            Observation("b", "bad", "ev-b", "ignored"),
        ]
        result = diagnose_with_provenance(
            observations,
            [self.FaultHypothesis("fault", {"a": "bad", "b": "bad"})],
            graph, min_independent_origins=2,
        )
        self.assertEqual(result.status, "UNKNOWN")
        self.assertIn("independent", result.rationale.lower())

    def test_disjoint_attested_roots_allow_unique_identification(self):
        from multiagent_ai.diagnosis import Observation, diagnose_with_provenance
        graph = self._graph(shared=False)
        observations = [
            Observation("a", "bad", "ev-a", "ignored"),
            Observation("b", "bad", "ev-b", "ignored"),
        ]
        result = diagnose_with_provenance(
            observations,
            [self.FaultHypothesis("fault", {"a": "bad", "b": "bad"})],
            graph, min_independent_origins=2,
        )
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.candidate_causes, ("fault",))

    def test_incomplete_or_unattested_lineage_fails_closed(self):
        from multiagent_ai.diagnosis import Observation, diagnose_with_provenance
        for complete, verified in ((False, True), (True, False)):
            with self.subTest(complete=complete, verified=verified):
                graph = self._graph(shared=False, complete=complete, verified=verified)
                observations = [
                    Observation("a", "bad", "ev-a", "ignored"),
                    Observation("b", "bad", "ev-b", "ignored"),
                ]
                result = diagnose_with_provenance(
                    observations,
                    [self.FaultHypothesis("fault", {"a": "bad", "b": "bad"})],
                    graph, min_independent_origins=2,
                )
                self.assertEqual(result.status, "UNKNOWN")

    def test_lineage_does_not_collapse_observationally_equivalent_causes(self):
        from multiagent_ai.diagnosis import Observation, diagnose_with_provenance
        graph = self._graph(shared=False)
        observations = [
            Observation("a", "bad", "ev-a", "ignored"),
            Observation("b", "bad", "ev-b", "ignored"),
        ]
        result = diagnose_with_provenance(
            observations,
            [
                self.FaultHypothesis("fault-a", {"a": "bad", "b": "bad"}),
                self.FaultHypothesis("fault-b", {"a": "bad", "b": "bad"}),
            ],
            graph, min_independent_origins=2,
        )
        self.assertEqual(result.status, "AMBIGUOUS")


class TraceComparisonBenchmarkTests(unittest.TestCase):
    def test_lineage_benchmark_distinguishes_shared_and_disjoint_roots(self):
        from multiagent_ai.trace_comparison import run_trace_comparison_benchmark
        report = run_trace_comparison_benchmark()
        rows = {item["scenario_id"]: item for item in report["per_scenario"]}
        self.assertEqual(
            rows["shared_origin_echo"]["output_only_no_lineage"]["status"],
            "IDENTIFIED",
        )
        self.assertEqual(
            rows["shared_origin_echo"]["full_trace_lineage_aware"]["status"],
            "UNKNOWN",
        )
        self.assertEqual(
            rows["independent_roots"]["full_trace_lineage_aware"]["status"],
            "IDENTIFIED",
        )

    def test_incomplete_or_untrusted_lineage_fails_closed(self):
        from multiagent_ai.trace_comparison import run_trace_comparison_benchmark
        report = run_trace_comparison_benchmark()
        rows = {item["scenario_id"]: item for item in report["per_scenario"]}
        for scenario in ("incomplete_lineage", "untrusted_root"):
            self.assertEqual(rows[scenario]["full_trace_lineage_aware"]["status"], "UNKNOWN")

    def test_observational_equivalence_remains_ambiguous(self):
        from multiagent_ai.trace_comparison import run_trace_comparison_benchmark
        report = run_trace_comparison_benchmark()
        row = next(item for item in report["per_scenario"]
                   if item["scenario_id"] == "observational_equivalence")
        self.assertEqual(row["full_trace_lineage_aware"]["status"], "AMBIGUOUS")

    def test_dependency_proxy_is_explicitly_not_claimed_as_defa_reproduction(self):
        from multiagent_ai.trace_comparison import run_trace_comparison_benchmark
        report = run_trace_comparison_benchmark()
        self.assertIn("not a faithful DeFA reproduction", report["protocol"]["deFA_fidelity"])
        self.assertEqual(report["llm_calls"], 0)


class TraceElephantContentAuditTests(unittest.TestCase):
    def test_annotation_template_redacts_url_query_and_hashes_call_id(self):
        import runpy
        from pathlib import Path
        script = Path(__file__).resolve().parents[1] / "scripts" / "run_traceelephant_dataset_audit.py"
        build = runpy.run_path(str(script))["build_annotation_template_rows"]
        cases = [{
            "task_id": "task-1", "run_id": "run-1",
            "trace": {"system_name": "test", "steps": [{
                "step_id": "2",
                "raw_record": {"input": {"messages": [
                    {"role": "assistant", "tool_calls": [
                        {"id": "secret-call-id", "function": {"name": "search",
                         "arguments": {"query": "q"}}}
                    ]},
                    {"role": "tool", "tool_call_id": "secret-call-id",
                     "content": "https://example.org/paper?token=private"},
                ]}},
            }]},
        }]
        rows = build(cases)
        self.assertEqual(len(rows), 1)
        self.assertNotIn("secret-call-id", rows[0]["call_id_sha256"])
        self.assertEqual(rows[0]["result_urls_query_redacted"], "https://example.org/paper")
        self.assertEqual(rows[0]["result_message_matched"], "true")


    def test_tool_call_linkage_requires_exact_explicit_id_match(self):
        import runpy
        from pathlib import Path
        script = Path(__file__).resolve().parents[1] / "scripts" / "run_traceelephant_dataset_audit.py"
        linkage = runpy.run_path(str(script))["_tool_call_linkage"]
        cases = [{
            "task_id": "task-1",
            "trace": {"steps": [{
                "raw_record": {"input": {"messages": [
                    {"role": "assistant", "tool_calls": [
                        {"id": "call-1", "function": {"name": "search", "arguments": {"url": "https://example.org"}}}
                    ]},
                    {"role": "tool", "tool_call_id": "call-1", "content": "result"},
                ]}},
            }]},
        }]
        report = linkage(cases)
        self.assertEqual(report["tool_calls_with_explicit_id"], 1)
        self.assertEqual(report["tool_results_with_explicit_call_id"], 1)
        self.assertEqual(report["matched_call_result_ids"], 1)
        self.assertEqual(report["unmatched_call_ids"], 0)


    def test_embedded_reference_scan_finds_candidates_without_claiming_lineage(self):
        import runpy
        from pathlib import Path
        script = Path(__file__).resolve().parents[1] / "scripts" / "run_traceelephant_dataset_audit.py"
        scan = runpy.run_path(str(script))["scan_embedded_references"]
        cases = [{
            "task_id": "task-1",
            "trace": {"steps": [{
                "step_id": "1",
                "raw_record": {
                    "input_context": {
                        "messages": [
                            {"content": "See https://example.org/paper.pdf and DOI 10.1234/abc.5678 [2]"}
                        ]
                    },
                    "tool_logs": [{"content": "Source: docs/report.pdf"}],
                },
            }]},
        }]
        report = scan(cases)
        counts = report["counts"]
        self.assertEqual(counts["traces_with_url"], 1)
        self.assertEqual(counts["traces_with_doi"], 1)
        self.assertEqual(counts["traces_with_numeric_citation"], 1)
        self.assertEqual(counts["traces_with_file_path"], 1)
        self.assertEqual(counts["traces_with_source_language_marker"], 1)
        self.assertTrue(report["interpretation"]["references_are_not_attested_lineage"])
        self.assertTrue(report["interpretation"]["url_or_doi_does_not_establish_source_root_identity"])


class TraceElephantAdapterTests(unittest.TestCase):
    def test_adapter_separates_gold_labels_from_model_visible_trace(self):
        from multiagent_ai.traceelephant import load_traceelephant_directory
        with tempfile.TemporaryDirectory() as folder:
            task = os.path.join(folder, "captain-runs-test", "task-001")
            os.makedirs(task)
            with open(os.path.join(task, "trace_metadata.json"), "w", encoding="utf-8") as handle:
                json.dump({
                    "task_instruction": "Answer using the retrieved evidence.",
                    "system_name": "Captain-Agent",
                    "mistake_agent": "researcher",
                    "mistake_step": 2,
                    "mistake_reason": "misread source",
                }, handle)
            with open(os.path.join(task, "step_records.json"), "w", encoding="utf-8") as handle:
                json.dump([
                    {"step_id": 1, "agent_id": "researcher",
                     "input_context": {"query": "q"}, "output_content": "answer",
                     "tool_logs": [{"tool": "search"}]},
                ], handle)
            cases = load_traceelephant_directory(folder)
            self.assertEqual(len(cases), 1)
            self.assertEqual(cases[0]["gold"]["mistake_agent"], "researcher")
            self.assertEqual(cases[0]["gold"]["mistake_step"], "2")
            trace = cases[0]["trace"]
            self.assertNotIn("mistake_agent", trace)
            self.assertNotIn("mistake_step", trace)
            self.assertEqual(trace["steps"][0]["agent_id"], "researcher")
            self.assertFalse(trace["provenance_available"])

    def test_adapter_skips_unlabeled_cases_by_default(self):
        from multiagent_ai.traceelephant import load_traceelephant_directory
        with tempfile.TemporaryDirectory() as folder:
            task = os.path.join(folder, "magentic-runs-test", "task-002")
            os.makedirs(task)
            with open(os.path.join(task, "trace_metadata.json"), "w", encoding="utf-8") as handle:
                json.dump({"task_instruction": "Task"}, handle)
            with open(os.path.join(task, "step_records.json"), "w", encoding="utf-8") as handle:
                json.dump([], handle)
            self.assertEqual(load_traceelephant_directory(folder), [])
            self.assertEqual(len(load_traceelephant_directory(folder, include_unlabeled=True)), 1)


    def test_shared_intermediate_transform_is_not_independent_evidence(self):
        from multiagent_ai.trace_comparison import run_trace_comparison_benchmark
        report = run_trace_comparison_benchmark()
        row = next(item for item in report["per_scenario"]
                   if item["scenario_id"] == "shared_transform_after_distinct_sources")
        self.assertEqual(row["full_trace_lineage_aware"]["status"], "UNKNOWN")
