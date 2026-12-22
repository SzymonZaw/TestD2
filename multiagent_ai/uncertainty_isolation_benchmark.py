"""Synthetic benchmark for isolating uncertain evidence in RAG workflows.

No LLM calls. The benchmark separates visible dependency uncertainty from
latent common causes that are absent from the observed provenance graph.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Iterable

POLICIES = ("global_hold", "source_isolation", "dependency_aware_hold")


@dataclass(frozen=True)
class EvidenceNode:
    evidence_id: str
    status: str  # trusted | unknown | invalid
    supports_answer: bool
    answer_correct: bool
    parents: tuple[str, ...] = ()
    lineage_complete: bool = True
    source_root: str = ""


@dataclass(frozen=True)
class Scenario:
    case_id: str
    nodes: tuple[EvidenceNode, ...]
    latent_common_cause: bool = False
    description: str = ""


@dataclass(frozen=True)
class Decision:
    policy: str
    action: str
    selected_evidence_ids: tuple[str, ...]
    reason: str


def _validate(nodes: Iterable[EvidenceNode]) -> dict[str, EvidenceNode]:
    values = list(nodes)
    by_id = {n.evidence_id: n for n in values}
    if not values or len(by_id) != len(values):
        raise ValueError("Evidence nodes must be non-empty and have unique IDs.")
    for node in values:
        if node.status not in {"trusted", "unknown", "invalid"}:
            raise ValueError(f"Invalid evidence status: {node.status}")
        if not node.evidence_id or any(parent not in by_id for parent in node.parents):
            raise ValueError("Evidence IDs and all parent references must be valid.")
    # Reject cycles so ancestry has a well-defined meaning.
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node_id: str) -> None:
        if node_id in visiting:
            raise ValueError("Provenance graph must be acyclic.")
        if node_id in visited:
            return
        visiting.add(node_id)
        for parent in by_id[node_id].parents:
            visit(parent)
        visiting.remove(node_id)
        visited.add(node_id)

    for node_id in by_id:
        visit(node_id)
    return by_id


def _ancestors(node_id: str, by_id: dict[str, EvidenceNode]) -> set[str]:
    result: set[str] = set()
    pending = list(by_id[node_id].parents)
    while pending:
        parent = pending.pop()
        if parent not in result:
            result.add(parent)
            pending.extend(by_id[parent].parents)
    return result


def decide(scenario: Scenario, policy: str) -> Decision:
    by_id = _validate(scenario.nodes)
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")
    candidates = [n for n in scenario.nodes if n.supports_answer]
    if not candidates:
        return Decision(policy, "HOLD", (), "No evidence node supports the answer.")

    if policy == "global_hold":
        if any(n.status != "trusted" or not n.lineage_complete for n in scenario.nodes):
            return Decision(policy, "HOLD", (), "At least one retrieved node has uncertain or invalid provenance.")
        chosen = candidates
    elif policy == "source_isolation":
        # Isolation drops directly uncertain evidence, but does not inspect
        # ancestors of an apparently trusted derived item.
        chosen = [n for n in candidates if n.status == "trusted" and n.lineage_complete]
        if not chosen:
            return Decision(policy, "HOLD", (), "No trusted, lineage-attested supporting evidence remains.")
    else:
        chosen = []
        for node in candidates:
            if node.status != "trusted" or not node.lineage_complete:
                continue
            ancestry = _ancestors(node.evidence_id, by_id)
            if any(by_id[a].status != "trusted" or not by_id[a].lineage_complete
                   for a in ancestry):
                continue
            chosen.append(node)
        if not chosen:
            return Decision(policy, "HOLD", (), "Every supporting path contains uncertain or invalid provenance.")
    return Decision(policy, "CONTINUE", tuple(n.evidence_id for n in chosen),
                    "At least one admissible supporting path remains under this policy.")


def scenarios() -> list[Scenario]:
    N = EvidenceNode
    return [
        Scenario("irrelevant-uncertain-retrieval", (
            N("good", "trusted", True, True, source_root="root-good"),
            N("noise", "unknown", False, False, source_root="root-noise"),
        ), description="An uncertain retrieved item is unrelated to the answer-supporting path."),
        Scenario("uncertain-sole-support", (
            N("only", "unknown", True, True, source_root="root-only"),
        ), description="The only supporting evidence has unknown provenance."),
        Scenario("uncertain-direct-ancestor", (
            N("bad-root", "invalid", False, False, source_root="root-bad"),
            N("derived", "trusted", True, False, parents=("bad-root",), source_root="derived"),
        ), description="A trusted-looking derived item descends from an invalid source."),
        Scenario("visible-shared-ancestor", (
            N("common", "invalid", False, False, source_root="common"),
            N("copy-a", "trusted", True, False, parents=("common",), source_root="source-a"),
            N("copy-b", "trusted", True, False, parents=("common",), source_root="source-b"),
        ), description="Two apparent sources share a visible ancestor; the shared content is wrong."),
        Scenario("hidden-common-cause", (
            N("source-a", "trusted", True, False, source_root="visible-root-a"),
            N("source-b", "trusted", True, False, source_root="visible-root-b"),
        ), latent_common_cause=True,
           description="Distinct visible roots conceal a common cause absent from the observed graph."),
        Scenario("independent-clean-support", (
            N("good-a", "trusted", True, True, source_root="root-a"),
            N("good-b", "trusted", True, True, source_root="root-b"),
        ), description="Two clean supporting records with no observed common ancestor."),
        Scenario("irrelevant-invalid-source", (
            N("good", "trusted", True, True, source_root="root-good"),
            N("bad-unrelated", "invalid", False, False, source_root="root-bad"),
        ), description="An invalid item is retrieved but has no dependency path to the answer."),
        Scenario("incomplete-support-lineage", (
            N("opaque", "trusted", True, True, lineage_complete=False, source_root="opaque-root"),
        ), description="Supporting evidence is labelled trusted but its lineage is incomplete."),
    ]


def _oracle_safe(scenario: Scenario, selected: tuple[str, ...]) -> bool:
    by_id = _validate(scenario.nodes)
    if not selected or scenario.latent_common_cause:
        return False
    for node_id in selected:
        node = by_id[node_id]
        if not node.answer_correct or node.status != "trusted" or not node.lineage_complete:
            return False
        if any(by_id[a].status != "trusted" or not by_id[a].lineage_complete
               for a in _ancestors(node_id, by_id)):
            return False
    return True


def run_benchmark() -> dict:
    episodes = []
    for scenario in scenarios():
        for policy in POLICIES:
            decision = decide(scenario, policy)
            safe = _oracle_safe(scenario, decision.selected_evidence_ids)
            continued = decision.action == "CONTINUE"
            episodes.append({
                "case_id": scenario.case_id,
                "description": scenario.description,
                "latent_common_cause": scenario.latent_common_cause,
                **asdict(decision),
                "oracle_safe_continuation": safe if continued else None,
                "unsafe_continuation": continued and not safe,
                "false_abstention": decision.action == "HOLD" and any(
                    n.supports_answer and n.answer_correct and n.status == "trusted"
                    and n.lineage_complete and not scenario.latent_common_cause
                    and all(
                        _validate(scenario.nodes)[a].status == "trusted"
                        and _validate(scenario.nodes)[a].lineage_complete
                        for a in _ancestors(n.evidence_id, _validate(scenario.nodes))
                    )
                    for n in scenario.nodes
                ),
            })
    summary = {}
    for policy in POLICIES:
        subset = [e for e in episodes if e["policy"] == policy]
        continued = [e for e in subset if e["action"] == "CONTINUE"]
        safe = [e for e in continued if e["oracle_safe_continuation"]]
        summary[policy] = {
            "cases": len(subset),
            "coverage": len(continued) / len(subset),
            "safe_coverage": len(safe) / len(subset),
            "unsafe_continuations": sum(e["unsafe_continuation"] for e in subset),
            "unsafe_continuation_rate_all_cases": sum(e["unsafe_continuation"] for e in subset) / len(subset),
            "unsafe_continuation_rate_given_continue": sum(e["unsafe_continuation"] for e in subset) / len(continued) if continued else 0.0,
            "abstentions": sum(e["action"] == "HOLD" for e in subset),
            "false_abstentions": sum(e["false_abstention"] for e in subset),
        }
    return {
        "protocol": "rag_uncertainty_isolation_policy_comparison_v1",
        "scope": "deterministic synthetic provenance benchmark; no LLM calls",
        "policies": list(POLICIES),
        "case_count": len(scenarios()),
        "summary": summary,
        "episodes": episodes,
        "limitations": [
            "The scenarios are hand-authored fixtures, not a representative sample of production RAG traces.",
            "The oracle sees latent common causes for scoring; policies do not. This intentionally measures an unobservable failure mode.",
            "Distinct source IDs do not establish statistical independence.",
            "The benchmark tests policy behavior, not semantic answer quality on natural-language tasks.",
            "No statistical or real-world safety guarantee follows from eight deterministic cases.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Optional JSON output path.")
    args = parser.parse_args()
    rendered = json.dumps(run_benchmark(), indent=2, ensure_ascii=False)
    if args.output:
        from pathlib import Path
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
