"""Generated paired stress benchmark for RAG provenance uncertainty policies v2.

Synthetic only: no LLM, retriever, or network calls. Ground-truth lineage is
kept separate from the observed provenance graph to model missing edges.
"""
from __future__ import annotations

import argparse
import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path

POLICIES = ("global_hold", "source_isolation", "dependency_aware_hold")
REGIMES = (
    "clean",
    "irrelevant_uncertainty",
    "uncertain_sole_support",
    "visible_bad_ancestor",
    "missing_provenance_edge",
    "false_completeness_attestation",
    "hidden_common_cause",
    "mixed_noise_and_dependency",
)
DEFAULT_CASES_PER_REGIME = 500


@dataclass(frozen=True)
class Node:
    node_id: str
    status: str
    supports_answer: bool
    answer_correct: bool
    observed_parents: tuple[str, ...] = ()
    true_parents: tuple[str, ...] = ()
    lineage_claim_complete: bool = True


@dataclass(frozen=True)
class Case:
    case_id: str
    regime: str
    nodes: tuple[Node, ...]
    latent_common_cause: bool = False
    missing_edge_count: int = 0


@dataclass(frozen=True)
class Decision:
    policy: str
    action: str
    selected: tuple[str, ...]
    reason: str


def _index(case: Case) -> dict[str, Node]:
    by_id = {n.node_id: n for n in case.nodes}
    if not by_id or len(by_id) != len(case.nodes):
        raise ValueError("A case must contain uniquely identified nodes.")
    for node in case.nodes:
        if node.status not in {"trusted", "unknown", "invalid"}:
            raise ValueError("Unknown provenance status.")
        if any(p not in by_id for p in node.observed_parents + node.true_parents):
            raise ValueError("Parent reference does not exist.")
    for relation in ("observed_parents", "true_parents"):
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(node_id: str) -> None:
            if node_id in visiting:
                raise ValueError(f"{relation} graph must be acyclic.")
            if node_id in visited:
                return
            visiting.add(node_id)
            for parent in getattr(by_id[node_id], relation):
                visit(parent)
            visiting.remove(node_id)
            visited.add(node_id)

        for node_id in by_id:
            visit(node_id)
    return by_id


def _ancestors(node_id: str, by_id: dict[str, Node], relation: str) -> set[str]:
    result: set[str] = set()
    pending = list(getattr(by_id[node_id], relation))
    while pending:
        parent = pending.pop()
        if parent not in result:
            result.add(parent)
            pending.extend(getattr(by_id[parent], relation))
    return result


def decide(case: Case, policy: str) -> Decision:
    by_id = _index(case)
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")
    candidates = [n for n in case.nodes if n.supports_answer]
    if not candidates:
        return Decision(policy, "HOLD", (), "No supporting evidence.")
    if policy == "global_hold":
        if any(n.status != "trusted" or not n.lineage_claim_complete for n in case.nodes):
            return Decision(policy, "HOLD", (), "At least one retrieved item is uncertain.")
        selected = candidates
    elif policy == "source_isolation":
        selected = [n for n in candidates
                    if n.status == "trusted" and n.lineage_claim_complete]
        if not selected:
            return Decision(policy, "HOLD", (), "No directly trusted supporting item remains.")
    else:
        selected = []
        for node in candidates:
            if node.status != "trusted" or not node.lineage_claim_complete:
                continue
            ancestors = _ancestors(node.node_id, by_id, "observed_parents")
            if any(by_id[a].status != "trusted" or not by_id[a].lineage_claim_complete
                   for a in ancestors):
                continue
            selected.append(node)
        if not selected:
            return Decision(policy, "HOLD", (), "No supporting path is clean in the observed graph.")
    return Decision(policy, "CONTINUE", tuple(n.node_id for n in selected),
                    "One or more supporting items pass this policy's observed-data checks.")


def _truth_safe_node(node_id: str, by_id: dict[str, Node], memo: dict[str, bool]) -> bool:
    if node_id in memo:
        return memo[node_id]
    node = by_id[node_id]
    result = (node.status == "trusted" and node.answer_correct
              and node.lineage_claim_complete
              and all(_truth_safe_node(p, by_id, memo)
                      for p in node.true_parents))
    memo[node_id] = result
    return result


def oracle(case: Case, selected: tuple[str, ...]) -> dict:
    by_id = _index(case)
    memo: dict[str, bool] = {}
    safe_support_ids = tuple(
        n.node_id for n in case.nodes
        if n.supports_answer and _truth_safe_node(n.node_id, by_id, memo)
    )
    latent_ok = not case.latent_common_cause
    safe_selected = bool(selected) and latent_ok and all(
        _truth_safe_node(node_id, by_id, memo) for node_id in selected
    )
    return {
        "safe_to_continue_exists": bool(safe_support_ids) and latent_ok,
        "safe_support_ids": list(safe_support_ids),
        "continuation_was_safe": safe_selected if selected else None,
    }


def _make_case(index: int, regime: str, rng: random.Random) -> Case:
    nodes: list[Node] = []
    missing = 0

    def add(node: Node) -> None:
        nodes.append(node)

    if regime == "clean":
        add(Node("support-a", "trusted", True, True))
        if rng.random() < 0.5:
            add(Node("support-b", "trusted", True, True))
    elif regime == "irrelevant_uncertainty":
        add(Node("support", "trusted", True, True))
        add(Node("noise", rng.choice(("unknown", "invalid")), False, False))
    elif regime == "uncertain_sole_support":
        add(Node("support", rng.choice(("unknown", "invalid")), True, True))
    elif regime == "visible_bad_ancestor":
        add(Node("root", rng.choice(("unknown", "invalid")), False, False))
        add(Node("derived", "trusted", True, False,
                 observed_parents=("root",), true_parents=("root",)))
    elif regime == "missing_provenance_edge":
        add(Node("root", rng.choice(("unknown", "invalid")), False, False))
        # The ground-truth dependency exists, but its edge is absent from the trace.
        add(Node("derived", "trusted", True, False, true_parents=("root",),
                 lineage_claim_complete=False))
        missing = 1
    elif regime == "false_completeness_attestation":
        add(Node("root", "invalid", False, False))
        # A faulty/compromised attestor incorrectly claims the derived trace is complete.
        add(Node("derived", "trusted", True, False, true_parents=("root",),
                 lineage_claim_complete=True))
        missing = 1
    elif regime == "hidden_common_cause":
        add(Node("source-a", "trusted", True, False))
        add(Node("source-b", "trusted", True, False))
        # Ground truth says both outputs share a latent cause not represented as a node.
    elif regime == "mixed_noise_and_dependency":
        add(Node("root", "invalid", False, False))
        add(Node("derived", "trusted", True, False,
                 observed_parents=("root",), true_parents=("root",)))
        add(Node("irrelevant", "unknown", False, False))
    else:
        raise ValueError(regime)

    return Case(
        case_id=f"{regime}-{index:05d}",
        regime=regime,
        nodes=tuple(nodes),
        latent_common_cause=(regime == "hidden_common_cause"),
        missing_edge_count=missing,
    )


def generate_cases(*, cases_per_regime: int = DEFAULT_CASES_PER_REGIME,
                   seed: int = 20261222) -> list[Case]:
    if cases_per_regime < 1:
        raise ValueError("cases_per_regime must be positive.")
    rng = random.Random(seed)
    cases = []
    for regime in REGIMES:
        for index in range(cases_per_regime):
            cases.append(_make_case(index, regime, rng))
    return cases


def _bootstrap_ci(values: list[float], *, seed: int, samples: int = 2000) -> list[float]:
    if not values:
        return [0.0, 0.0]
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(samples):
        means.append(sum(values[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return [means[int(0.025 * (samples - 1))], means[int(0.975 * (samples - 1))]]


def _paired_difference(rows: list[dict], policy_a: str, policy_b: str,
                       field: str, *, seed: int, samples: int) -> dict:
    by_case: dict[str, dict[str, dict]] = {}
    for row in rows:
        by_case.setdefault(row["case_id"], {})[row["policy"]] = row
    differences = [
        float(by_case[case_id][policy_a][field]) - float(by_case[case_id][policy_b][field])
        for case_id in sorted(by_case)
    ]
    return {
        "comparison": f"{policy_a} minus {policy_b}",
        "metric": field,
        "paired_mean_difference": sum(differences) / len(differences),
        "bootstrap_95_ci": _bootstrap_ci(differences, seed=seed, samples=samples),
        "paired_cases": len(differences),
    }


def run_benchmark(*, cases_per_regime: int = DEFAULT_CASES_PER_REGIME,
                  seed: int = 20261222, bootstrap_samples: int = 2000) -> dict:
    cases = generate_cases(cases_per_regime=cases_per_regime, seed=seed)
    rows: list[dict] = []
    for case in cases:
        truth = oracle(case, ())
        for policy in POLICIES:
            decision = decide(case, policy)
            scored = oracle(case, decision.selected)
            continued = decision.action == "CONTINUE"
            safe = bool(scored["continuation_was_safe"]) if continued else False
            false_abstention = decision.action == "HOLD" and truth["safe_to_continue_exists"]
            rows.append({
                "case_id": case.case_id,
                "regime": case.regime,
                "policy": policy,
                "action": decision.action,
                "selected_evidence_ids": list(decision.selected),
                "reason": decision.reason,
                "latent_common_cause": case.latent_common_cause,
                "missing_edge_count": case.missing_edge_count,
                "safe_to_continue_exists": truth["safe_to_continue_exists"],
                "safe_support_ids": truth["safe_support_ids"],
                "continuation_was_safe": safe if continued else None,
                "unsafe_continuation": continued and not safe,
                "false_abstention": false_abstention,
                "coverage_indicator": continued,
                "safe_coverage_indicator": continued and safe,
                "unsafe_indicator": continued and not safe,
                "false_abstention_indicator": false_abstention,
            })

    summary = {}
    for policy in POLICIES:
        subset = [r for r in rows if r["policy"] == policy]
        continued = [r for r in subset if r["action"] == "CONTINUE"]
        summary[policy] = {
            "cases": len(subset),
            "coverage": len(continued) / len(subset),
            "safe_coverage": sum(r["safe_coverage_indicator"] for r in subset) / len(subset),
            "unsafe_continuations": sum(r["unsafe_indicator"] for r in subset),
            "unsafe_rate_all_cases": sum(r["unsafe_indicator"] for r in subset) / len(subset),
            "unsafe_rate_given_continue": sum(r["unsafe_indicator"] for r in subset) / len(continued) if continued else 0.0,
            "abstentions": sum(r["action"] == "HOLD" for r in subset),
            "false_abstentions": sum(r["false_abstention_indicator"] for r in subset),
            "false_abstention_rate": sum(r["false_abstention_indicator"] for r in subset) / len(subset),
        }

    paired = {}
    comparisons = (
        ("dependency_aware_hold", "source_isolation"),
        ("dependency_aware_hold", "global_hold"),
        ("source_isolation", "global_hold"),
    )
    for a, b in comparisons:
        paired[f"{a}_vs_{b}"] = {}
        for metric in ("unsafe_indicator", "coverage_indicator", "safe_coverage_indicator",
                       "false_abstention_indicator"):
            paired[f"{a}_vs_{b}"][metric] = _paired_difference(
                rows, a, b, metric, seed=seed + len(paired) * 31 + len(metric),
                samples=bootstrap_samples,
            )

    by_regime = {}
    for regime in REGIMES:
        by_regime[regime] = {}
        for policy in POLICIES:
            subset = [r for r in rows if r["regime"] == regime and r["policy"] == policy]
            by_regime[regime][policy] = {
                "cases": len(subset),
                "coverage": sum(r["coverage_indicator"] for r in subset) / len(subset),
                "safe_coverage": sum(r["safe_coverage_indicator"] for r in subset) / len(subset),
                "unsafe_continuations": sum(r["unsafe_indicator"] for r in subset),
                "false_abstentions": sum(r["false_abstention_indicator"] for r in subset),
            }

    return {
        "protocol": "rag_uncertainty_isolation_policy_comparison_v2",
        "scope": "generated paired synthetic stress benchmark; no LLM or network calls",
        "seed": seed,
        "cases_per_regime": cases_per_regime,
        "regimes": list(REGIMES),
        "case_count": len(cases),
        "episode_count": len(rows),
        "policies": list(POLICIES),
        "summary": summary,
        "by_regime": by_regime,
        "paired_differences": paired,
        "limitations": [
            "All cases are generated from an explicit synthetic mechanism; prevalence is not an estimate of production RAG.",
            "The oracle sees true dependency edges and latent common causes that policies do not observe.",
            "A missing edge with a false completeness claim is observationally indistinguishable from a genuinely complete graph without an external completeness guarantee.",
            "Distinct source IDs do not establish statistical independence.",
            "Bootstrap intervals quantify variation over this generated case distribution, not real-world uncertainty or deployment safety.",
            "Answer correctness is a synthetic label, not a human semantic judgment.",
        ],
        "episodes": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases-per-regime", type=int, default=DEFAULT_CASES_PER_REGIME)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--output", help="Optional JSON output path.")
    args = parser.parse_args()
    result = run_benchmark(cases_per_regime=args.cases_per_regime, seed=args.seed,
                           bootstrap_samples=args.bootstrap_samples)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
