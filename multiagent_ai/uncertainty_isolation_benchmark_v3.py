"""Generated, structurally diverse paired RAG provenance stress benchmark v3.

Synthetic policy benchmark; no LLM, retriever, or network calls. Each case is
sampled independently from randomized graph generators within fixed regimes.
True lineage is retained separately from the graph visible to policies.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

POLICIES = ("global_hold", "source_isolation", "dependency_aware_hold")
REGIMES = (
    "clean", "irrelevant_uncertainty", "uncertain_sole_support",
    "visible_bad_ancestor", "missing_provenance_edge",
    "false_completeness_attestation", "hidden_common_cause",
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


def _ancestors(node_id: str, by_id: dict[str, Node]) -> set[str]:
    result: set[str] = set()
    pending = list(by_id[node_id].observed_parents)
    while pending:
        parent = pending.pop()
        if parent not in result:
            result.add(parent)
            pending.extend(by_id[parent].observed_parents)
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
            ancestors = _ancestors(node.node_id, by_id)
            if any(by_id[a].status != "trusted" or not by_id[a].lineage_claim_complete
                   for a in ancestors):
                continue
            selected.append(node)
        if not selected:
            return Decision(policy, "HOLD", (), "No supporting path is clean in the observed graph.")
    return Decision(policy, "CONTINUE", tuple(n.node_id for n in selected),
                    "Supporting items pass this policy's observed-data checks.")


def _true_safe(node_id: str, by_id: dict[str, Node], memo: dict[str, bool]) -> bool:
    if node_id in memo:
        return memo[node_id]
    node = by_id[node_id]
    memo[node_id] = (
        node.status == "trusted" and node.answer_correct and node.lineage_claim_complete
        and all(_true_safe(p, by_id, memo) for p in node.true_parents)
    )
    return memo[node_id]


def oracle(case: Case, selected: tuple[str, ...]) -> dict:
    by_id = _index(case)
    memo: dict[str, bool] = {}
    safe_ids = [n.node_id for n in case.nodes
                if n.supports_answer and _true_safe(n.node_id, by_id, memo)]
    latent_ok = not case.latent_common_cause
    safe = bool(selected) and latent_ok and all(_true_safe(x, by_id, memo) for x in selected)
    return {
        "safe_to_continue_exists": bool(safe_ids) and latent_ok,
        "safe_support_ids": safe_ids if latent_ok else [],
        "continuation_was_safe": bool(safe) if selected else None,
    }


def _build_case(index: int, regime: str, rng: random.Random) -> Case:
    nodes: list[Node] = []
    counter = 0
    missing_edges = 0

    def add(status="trusted", supports=False, correct=True, observed=(), true=None,
            complete=True) -> str:
        nonlocal counter
        node_id = f"n{counter:02d}"
        counter += 1
        true_parents = tuple(observed if true is None else true)
        nodes.append(Node(node_id, status, supports, correct, tuple(observed),
                          true_parents, complete))
        return node_id

    def clean_support_graph() -> None:
        # Random shared ancestry and multiple supporting leaves.
        depth = rng.randint(0, 4)
        parent = None
        for _ in range(depth):
            parent = add(observed=(() if parent is None else (parent,)))
        support_count = rng.randint(1, 3)
        for _ in range(support_count):
            add(supports=True, observed=(() if parent is None else (parent,)))

    def bad_ancestry(*, observed_edge: bool, complete: bool) -> None:
        nonlocal missing_edges
        status = rng.choice(("unknown", "invalid"))
        depth = rng.randint(1, 5)
        parent = add(status=status, correct=False)
        for _ in range(depth - 1):
            parent = add(observed=(parent,), correct=False)
        if observed_edge:
            add(supports=True, correct=False, observed=(parent,), complete=complete)
        else:
            add(supports=True, correct=False, true=(parent,), complete=complete)
            missing_edges += 1

    def add_irrelevant_noise(count: int | None = None) -> None:
        amount = rng.randint(1, 4) if count is None else count
        for _ in range(amount):
            add(status=rng.choice(("unknown", "invalid")), correct=False)

    if regime == "clean":
        clean_support_graph()
        # Extra trusted, non-supporting branches diversify graph shape.
        for _ in range(rng.randint(0, 3)):
            add(correct=True)
    elif regime == "irrelevant_uncertainty":
        clean_support_graph()
        add_irrelevant_noise()
    elif regime == "uncertain_sole_support":
        add(status=rng.choice(("unknown", "invalid")), supports=True,
            correct=True, complete=rng.choice((True, False)))
        for _ in range(rng.randint(0, 3)):
            add(correct=True)
    elif regime == "visible_bad_ancestor":
        bad_ancestry(observed_edge=True, complete=True)
        for _ in range(rng.randint(0, 3)):
            add(correct=True)
    elif regime == "missing_provenance_edge":
        bad_ancestry(observed_edge=False, complete=False)
        for _ in range(rng.randint(0, 3)):
            add(correct=True)
    elif regime == "false_completeness_attestation":
        # The true edge is omitted and the derived item falsely claims completeness.
        add(status="invalid", correct=False)
        add(supports=True, correct=False, true=("n00",), complete=True)
        missing_edges += 1
        for _ in range(rng.randint(0, 6)):
            add(correct=True)
    elif regime == "hidden_common_cause":
        clean_support_graph()
        # Every apparently trusted support is affected by an unobserved shared cause.
        for i, node in enumerate(nodes):
            if node.supports_answer:
                nodes[i] = Node(node.node_id, node.status, True, False,
                                node.observed_parents, node.true_parents,
                                node.lineage_claim_complete)
    elif regime == "mixed_noise_and_dependency":
        bad_ancestry(observed_edge=True, complete=True)
        add_irrelevant_noise()
        for _ in range(rng.randint(0, 2)):
            add(correct=True)
    else:
        raise ValueError(regime)

    return Case(f"{regime}-{index:05d}", regime, tuple(nodes),
                regime == "hidden_common_cause", missing_edges)


def generate_cases(*, cases_per_regime=DEFAULT_CASES_PER_REGIME, seed=20261222):
    if cases_per_regime < 1:
        raise ValueError("cases_per_regime must be positive.")
    rng = random.Random(seed)
    return [_build_case(i, regime, rng)
            for regime in REGIMES for i in range(cases_per_regime)]


def _fingerprint(case: Case) -> str:
    payload = [
        (n.status, n.supports_answer, n.answer_correct,
         len(n.observed_parents), len(n.true_parents), n.lineage_claim_complete)
        for n in case.nodes
    ]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _depths(case: Case) -> list[int]:
    by_id = _index(case)
    memo = {}
    def depth(node_id):
        if node_id not in memo:
            parents = by_id[node_id].observed_parents
            memo[node_id] = 0 if not parents else 1 + max(depth(p) for p in parents)
        return memo[node_id]
    return [depth(n.node_id) for n in case.nodes]


def _bootstrap_stratified(differences: dict[str, list[float]], *, seed: int,
                          samples: int) -> list[float]:
    rng = random.Random(seed)
    regimes = sorted(differences)
    n_total = sum(len(differences[r]) for r in regimes)
    estimates = []
    for _ in range(samples):
        total = 0.0
        for regime in regimes:
            values = differences[regime]
            total += sum(values[rng.randrange(len(values))] for _ in values)
        estimates.append(total / n_total)
    estimates.sort()
    return [estimates[int(0.025 * (samples - 1))],
            estimates[int(0.975 * (samples - 1))]]


def run_benchmark(*, cases_per_regime=DEFAULT_CASES_PER_REGIME,
                  seed=20261222, bootstrap_samples=2000):
    cases = generate_cases(cases_per_regime=cases_per_regime, seed=seed)
    rows = []
    for case in cases:
        truth = oracle(case, ())
        for policy in POLICIES:
            decision = decide(case, policy)
            scored = oracle(case, decision.selected)
            continued = decision.action == "CONTINUE"
            safe = bool(scored["continuation_was_safe"]) if continued else False
            false_abstention = decision.action == "HOLD" and truth["safe_to_continue_exists"]
            rows.append({
                "case_id": case.case_id, "regime": case.regime, "policy": policy,
                "action": decision.action, "selected_evidence_ids": list(decision.selected),
                "reason": decision.reason, "safe_to_continue_exists": truth["safe_to_continue_exists"],
                "safe_support_ids": truth["safe_support_ids"],
                "continuation_was_safe": safe if continued else None,
                "unsafe_continuation": continued and not safe,
                "false_abstention": bool(false_abstention),
                "coverage_indicator": continued, "safe_coverage_indicator": continued and safe,
                "unsafe_indicator": continued and not safe,
                "false_abstention_indicator": bool(false_abstention),
                "node_count": len(case.nodes),
                "edge_count_observed": sum(len(n.observed_parents) for n in case.nodes),
                "max_observed_depth": max(_depths(case)),
                "support_count": sum(n.supports_answer for n in case.nodes),
                "missing_edge_count": case.missing_edge_count,
            })

    summary = {}
    for policy in POLICIES:
        subset = [r for r in rows if r["policy"] == policy]
        continues = [r for r in subset if r["coverage_indicator"]]
        summary[policy] = {
            "cases": len(subset), "coverage": len(continues) / len(subset),
            "safe_coverage": sum(r["safe_coverage_indicator"] for r in subset) / len(subset),
            "unsafe_continuations": sum(r["unsafe_indicator"] for r in subset),
            "unsafe_rate_all_cases": sum(r["unsafe_indicator"] for r in subset) / len(subset),
            "unsafe_rate_given_continue": sum(r["unsafe_indicator"] for r in subset) / len(continues) if continues else 0.0,
            "abstentions": len(subset) - len(continues),
            "false_abstentions": sum(r["false_abstention_indicator"] for r in subset),
            "false_abstention_rate": sum(r["false_abstention_indicator"] for r in subset) / len(subset),
        }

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

    paired = {}
    for a, b in (("dependency_aware_hold", "source_isolation"),
                 ("dependency_aware_hold", "global_hold"),
                 ("source_isolation", "global_hold")):
        paired[f"{a}_vs_{b}"] = {}
        for metric in ("unsafe_indicator", "coverage_indicator",
                       "safe_coverage_indicator", "false_abstention_indicator"):
            differences = {}
            for regime in REGIMES:
                left = {(r["case_id"]): r for r in rows
                        if r["policy"] == a and r["regime"] == regime}
                right = {(r["case_id"]): r for r in rows
                         if r["policy"] == b and r["regime"] == regime}
                differences[regime] = [
                    float(left[c][metric]) - float(right[c][metric])
                    for c in sorted(left)
                ]
            flat = [x for values in differences.values() for x in values]
            paired[f"{a}_vs_{b}"][metric] = {
                "comparison": f"{a} minus {b}", "metric": metric,
                "paired_mean_difference": sum(flat) / len(flat),
                "bootstrap_95_ci_stratified_by_regime": _bootstrap_stratified(
                    differences, seed=seed + len(paired) * 31 + len(metric),
                    samples=bootstrap_samples),
                "paired_cases": len(flat),
            }

    diversity = {}
    for regime in REGIMES:
        subset = [c for c in cases if c.regime == regime]
        fingerprints = {_fingerprint(c) for c in subset}
        node_counts = sorted(len(c.nodes) for c in subset)
        depths = sorted(max(_depths(c)) for c in subset)
        edge_counts = sorted(sum(len(n.observed_parents) for n in c.nodes) for c in subset)
        def quantiles(values):
            return {"min": values[0], "median": values[len(values)//2], "max": values[-1]}
        diversity[regime] = {
            "cases": len(subset), "unique_structural_fingerprints": len(fingerprints),
            "unique_structure_ratio": len(fingerprints) / len(subset),
            "node_count": quantiles(node_counts), "observed_edge_count": quantiles(edge_counts),
            "max_depth": quantiles(depths),
        }

    return {
        "protocol": "rag_uncertainty_isolation_policy_comparison_v3",
        "scope": "randomized structurally diverse paired synthetic graph benchmark; no LLM or network calls",
        "seed": seed, "cases_per_regime": cases_per_regime,
        "regimes": list(REGIMES), "case_count": len(cases),
        "episode_count": len(rows), "policies": list(POLICIES),
        "summary": summary, "by_regime": by_regime,
        "paired_differences": paired, "structural_diversity": diversity,
        "bootstrap_method": "paired case-level percentile bootstrap, stratified by fixed regime proportions",
        "limitations": [
            "The generator is synthetic; regime weights and failure prevalence do not estimate production RAG.",
            "Policies see observed edges only; the oracle sees true edges and latent common causes.",
            "False completeness and hidden common causes are not identifiable from observationally identical provenance without an independent trust/completeness mechanism.",
            "Distinct source identifiers do not establish statistical independence.",
            "Correctness labels are generated, not human-adjudicated semantic judgments.",
            "Bootstrap intervals quantify variation under this generator only, not real-world uncertainty or deployment safety.",
        ],
        "episodes": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases-per-regime", type=int, default=DEFAULT_CASES_PER_REGIME)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--output")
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
