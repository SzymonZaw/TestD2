"""Controlled trace/provenance comparison benchmark.

The dependency-graph comparator is a transparent structural proxy inspired by
DeFA's event-dependency/failure-propagation stages. It is NOT a reproduction
of DeFA: it consumes synthetic contract-violation annotations and does not
run DeFA's LLM candidate-recall or adjudication prompts.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .contracts import Diagnosis, ProvenanceNode
from .diagnosis import FaultHypothesis, Observation, diagnose, diagnose_with_provenance
from .provenance import ProvenanceGraph


def _node(node_id: str, kind: str, parents: tuple[str, ...] = (), *,
          complete: bool = True, verified: bool = True,
          origin: str | None = None, step: int = 0,
          violation: bool = False, cause: str | None = None) -> ProvenanceNode:
    attrs: dict[str, Any] = {
        "lineage_complete": complete,
        "origin_verified": verified,
        "step_index": step,
        "contract_violation": violation,
    }
    if origin is not None:
        attrs["origin_id"] = origin
    if cause is not None:
        attrs["candidate_cause"] = cause
    return ProvenanceNode(node_id, kind, node_id, parents, attrs)


def _episode(
    scenario_id: str,
    observations: list[tuple[str, str, str]],
    hypotheses: list[tuple[str, dict[str, str]]],
    nodes: list[ProvenanceNode],
    terminal_ids: tuple[str, ...],
    truth_cause: str,
    truth_status: str,
) -> dict[str, Any]:
    graph = ProvenanceGraph()
    for node in nodes:
        graph.add(node)
    return {
        "scenario_id": scenario_id,
        "observations": [
            Observation(channel, value, evidence_id, f"agent:{channel}", True, True)
            for channel, value, evidence_id in observations
        ],
        "hypotheses": [FaultHypothesis(cause, signature) for cause, signature in hypotheses],
        "graph": graph,
        "terminal_ids": terminal_ids,
        "truth_cause": truth_cause,
        "truth_status": truth_status,
        "trace": {
            "trace_id": f"synthetic-{scenario_id}",
            "task_instruction": "Determine whether the evidence supports the requested claim.",
            "task_outcome": "failed" if truth_status != "IDENTIFIED" or truth_cause != "no_fault" else "succeeded",
            "steps": [
                {
                    "step_id": node.node_id,
                    "agent_id": node.attributes.get("agent_id", node.node_type),
                    "input_context": {"parent_ids": list(node.parent_ids)},
                    "output_content": node.label,
                    "tool_logs": [],
                    "parent_ids": list(node.parent_ids),
                    "contract_violation": node.attributes.get("contract_violation", False),
                }
                for node in nodes
            ],
        },
    }


def generate_trace_episodes() -> tuple[dict[str, Any], ...]:
    """Create paired fixtures varying root sharing, lineage trust and ambiguity."""
    episodes = []

    episodes.append(_episode(
        "shared_origin_echo",
        [("agent_a", "bad", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("shared_source_fault", {"agent_a": "bad", "agent_b": "bad"}),
         ("agent_transform_fault", {"agent_a": "bad", "agent_b": "bad"})],
        [
            _node("src", "source", origin="doc-1", step=0, violation=True,
                  cause="shared_source_fault"),
            _node("ev-a", "observation", ("src",), step=1),
            _node("ev-b", "observation", ("src",), step=2),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=3),
        ], ("terminal",), "shared_source_fault", "UNKNOWN",
    ))

    episodes.append(_episode(
        "independent_roots",
        [("agent_a", "bad", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("independent_source_fault", {"agent_a": "bad", "agent_b": "bad"}),
         ("agent_transform_fault", {"agent_a": "bad", "agent_b": "ok"})],
        [
            _node("src-a", "source", origin="doc-A", step=0, violation=True,
                  cause="independent_source_fault"),
            _node("src-b", "source", origin="doc-B", step=1, violation=True,
                  cause="independent_source_fault"),
            _node("ev-a", "observation", ("src-a",), step=2),
            _node("ev-b", "observation", ("src-b",), step=3),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=4),
        ], ("terminal",), "independent_source_fault", "IDENTIFIED",
    ))

    episodes.append(_episode(
        "shared_transform_after_distinct_sources",
        [("agent_a", "bad", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("shared_transform_fault", {"agent_a": "bad", "agent_b": "bad"}),
         ("independent_source_fault", {"agent_a": "bad", "agent_b": "bad"})],
        [
            _node("src-a", "source", origin="doc-A", step=0),
            _node("src-b", "source", origin="doc-B", step=1),
            _node("transform", "activity", ("src-a", "src-b"), step=2,
                  violation=True, cause="shared_transform_fault"),
            _node("ev-a", "observation", ("transform",), step=3),
            _node("ev-b", "observation", ("transform",), step=4),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=5),
        ], ("terminal",), "shared_transform_fault", "UNKNOWN",
    ))

    episodes.append(_episode(
        "incomplete_lineage",
        [("agent_a", "bad", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("shared_source_fault", {"agent_a": "bad", "agent_b": "bad"}),
         ("agent_transform_fault", {"agent_a": "bad", "agent_b": "bad"})],
        [
            _node("src", "source", origin="doc-1", step=0, complete=False,
                  violation=True, cause="shared_source_fault"),
            _node("ev-a", "observation", ("src",), step=1),
            _node("ev-b", "observation", ("src",), step=2),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=3),
        ], ("terminal",), "shared_source_fault", "UNKNOWN",
    ))

    episodes.append(_episode(
        "observational_equivalence",
        [("agent_a", "bad", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("source_fault", {"agent_a": "bad", "agent_b": "bad"}),
         ("communication_fault", {"agent_a": "bad", "agent_b": "bad"})],
        [
            _node("src-a", "source", origin="doc-A", step=0),
            _node("src-b", "source", origin="doc-B", step=1),
            _node("ev-a", "observation", ("src-a",), step=2),
            _node("ev-b", "observation", ("src-b",), step=3),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=4),
        ], ("terminal",), "source_fault", "AMBIGUOUS",
    ))

    episodes.append(_episode(
        "out_of_model",
        [("agent_a", "corrupt", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("shared_source_fault", {"agent_a": "bad", "agent_b": "bad"}),
         ("agent_transform_fault", {"agent_a": "bad", "agent_b": "ok"})],
        [
            _node("src-a", "source", origin="doc-A", step=0),
            _node("src-b", "source", origin="doc-B", step=1),
            _node("ev-a", "observation", ("src-a",), step=2),
            _node("ev-b", "observation", ("src-b",), step=3),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=4),
        ], ("terminal",), "unmodeled_fault", "UNKNOWN",
    ))

    episodes.append(_episode(
        "untrusted_root",
        [("agent_a", "bad", "ev-a"), ("agent_b", "bad", "ev-b")],
        [("independent_source_fault", {"agent_a": "bad", "agent_b": "bad"})],
        [
            _node("src-a", "source", origin="doc-A", step=0, verified=False,
                  violation=True, cause="independent_source_fault"),
            _node("src-b", "source", origin="doc-B", step=1, verified=True,
                  violation=True, cause="independent_source_fault"),
            _node("ev-a", "observation", ("src-a",), step=2),
            _node("ev-b", "observation", ("src-b",), step=3),
            _node("terminal", "outcome", ("ev-a", "ev-b"), step=4),
        ], ("terminal",), "independent_source_fault", "UNKNOWN",
    ))

    return tuple(episodes)


def dependency_graph_proxy(episode: dict[str, Any]) -> Diagnosis:
    """Select earliest contract-violating ancestor of terminal outcomes.

    This deterministic proxy uses explicit synthetic monitor annotations.
    It tests the graph traversal operator only; it is not DeFA's LLM method.
    """
    graph = episode["graph"]
    ancestors: set[str] = set()
    for terminal_id in episode["terminal_ids"]:
        ancestors |= graph.ancestors(terminal_id) | {terminal_id}
    candidates = []
    for node in graph.nodes:
        if node.node_id not in ancestors or not node.attributes.get("contract_violation"):
            continue
        cause = node.attributes.get("candidate_cause")
        if cause:
            candidates.append((int(node.attributes.get("step_index", 0)), str(cause), node.node_id))
    if not candidates:
        return Diagnosis("UNKNOWN", rationale="No annotated contract-violating ancestor is visible.")
    earliest = min(item[0] for item in candidates)
    causes = tuple(sorted({cause for step, cause, _ in candidates if step == earliest}))
    evidence = tuple(node_id for step, _, node_id in candidates if step == earliest)
    if len(causes) > 1:
        return Diagnosis("AMBIGUOUS", causes, evidence,
                         "Several earliest dependency-graph violations have different causes.")
    return Diagnosis("IDENTIFIED", causes, evidence,
                     "Earliest annotated contract violation on the dependency path.")


def _metrics(rows: list[dict[str, Any]], method: str) -> dict[str, float | int]:
    total = len(rows)
    correct_status = identified = false_attribution = unsupported = 0
    for row in rows:
        result: Diagnosis = row[method]
        correct_status += result.status == row["truth_status"]
        identified += result.status == "IDENTIFIED"
        if result.status == "IDENTIFIED" and result.candidate_causes != (row["truth_cause"],):
            false_attribution += 1
        if result.status == "IDENTIFIED" and row["truth_status"] != "IDENTIFIED":
            unsupported += 1
    return {
        "episodes": total,
        "status_accuracy": correct_status / total,
        "identification_coverage": identified / total,
        "false_attribution_rate_per_episode": false_attribution / total,
        "unsupported_identification_rate": unsupported / total,
    }


def run_trace_comparison_benchmark() -> dict[str, Any]:
    """Run paired, deterministic structural comparison; no LLM calls are made."""
    evaluated = []
    for episode in generate_trace_episodes():
        observations = episode["observations"]
        hypotheses = episode["hypotheses"]
        no_lineage = diagnose(observations, hypotheses, min_independent_origins=2)
        lineage = diagnose_with_provenance(
            observations, hypotheses, episode["graph"], min_independent_origins=2,
        )
        dependency = dependency_graph_proxy(episode)
        evaluated.append({
            "scenario_id": episode["scenario_id"],
            "truth_cause": episode["truth_cause"],
            "truth_status": episode["truth_status"],
            "output_only_no_lineage": no_lineage,
            "full_trace_dependency_proxy": dependency,
            "full_trace_lineage_aware": lineage,
            "trace_schema": episode["trace"],
        })

    methods = (
        "output_only_no_lineage",
        "full_trace_dependency_proxy",
        "full_trace_lineage_aware",
    )
    return {
        "schema_version": "trace-lineage-comparison-0.1",
        "benchmark_type": "controlled_synthetic_mechanism_test",
        "episodes": len(evaluated),
        "llm_calls": 0,
        "methods": {method: _metrics(evaluated, method) for method in methods},
        "per_scenario": [
            {
                "scenario_id": row["scenario_id"],
                "truth_status": row["truth_status"],
                **{
                    method: {
                        "status": row[method].status,
                        "candidate_causes": list(row[method].candidate_causes),
                        "rationale": row[method].rationale,
                    }
                    for method in methods
                },
            }
            for row in evaluated
        ],
        "protocol": {
            "paired_inputs": "all methods receive projections of the same synthetic episode",
            "output_only_no_lineage": "finite-signature diagnosis treats each agent channel as a separate origin",
            "full_trace_dependency_proxy": "backward traversal over the event/provenance DAG and earliest annotated contract violation",
            "full_trace_lineage_aware": "finite-signature diagnosis plus source-root disjointness and fail-closed lineage checks",
            "ground_truth": "evaluator-only fields; never passed to diagnosis methods",
            "deFA_fidelity": "the dependency proxy is not a faithful DeFA reproduction; it uses synthetic contract-violation annotations and no LLM candidate recall, semantic edge inference, segmentation, or LLM adjudication",
            "trace_elephant_relation": "synthetic trace records follow the broad full-observability fields (step ID, agent, input context, output, tool logs); this is not the TraceElephant dataset",
        },
        "limitations": [
            "Seven hand-authored scenarios; no empirical generalization claim.",
            "The graph proxy receives synthetic contract-violation annotations unavailable in raw traces without a monitor or judge.",
            "No LLM-based semantic dependency extraction or counterfactual replay is performed.",
            "The benchmark does not load TraceElephant's 220 annotated failed traces.",
            "Lineage trust flags are fixture inputs, not cryptographic attestations.",
            "Pairwise disjoint source roots do not imply statistical independence or absence of hidden common causes.",
        ],
    }


def write_trace_comparison_report(report: dict[str, Any], output: str | Path) -> None:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    print(json.dumps(run_trace_comparison_benchmark(), indent=2, sort_keys=True))
