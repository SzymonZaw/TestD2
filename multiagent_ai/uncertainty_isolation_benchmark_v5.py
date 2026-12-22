"""Selective-attestation RAG provenance benchmark v5.

Synthetic only. Reuses v4's paired factorial DAG-family generator.
Selective policy uses dependency-aware evidence by default when there is no
contradictory attestation; once a contradiction is observed, it may continue
only with a fully attested supporting path.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from multiagent_ai.uncertainty_isolation_benchmark_v4 import (
    CORRUPTION_LEVELS, ATTESTATION_COVERAGE_LEVELS, Node, Case,
    generate_cases, _index, _ancestors, _true_safe, _oracle, decide as v4_decide,
)

POLICIES = (
    "global_hold",
    "source_isolation",
    "dependency_aware_hold",
    "selective_attestation",
    "oracle_upper_bound",
)


def _path_state(node_id, by_id):
    """Return VERIFIED, UNVERIFIED, or CONTRADICTED for observed support lineage."""
    lineage = {node_id} | _ancestors(node_id, by_id)
    nodes = [by_id[x] for x in lineage]
    if any(n.observed_status == "invalid" or n.attestation == "invalid" for n in nodes):
        return "CONTRADICTED", lineage
    if any(n.observed_status != "trusted" for n in nodes):
        return "UNVERIFIED", lineage
    if all(n.attestation == "valid" for n in nodes):
        return "VERIFIED", lineage
    return "UNVERIFIED", lineage


def decide(case, policy):
    if policy in ("global_hold", "source_isolation", "dependency_aware_hold"):
        return v4_decide(case, policy)
    if policy == "oracle_upper_bound":
        by_id = _index(case)
        memo = {}
        selected = [
            n.node_id for n in case.nodes
            if n.supports_answer and _true_safe(n.node_id, by_id, memo)
        ]
        if case.latent_common_cause:
            return "HOLD", ()
        return ("CONTINUE", tuple(selected)) if selected else ("HOLD", ())
    if policy != "selective_attestation":
        raise ValueError(policy)

    by_id = _index(case)
    supports = [n for n in case.nodes if n.supports_answer]
    if not supports:
        return "HOLD", ()

    states = []
    for n in supports:
        state, lineage = _path_state(n.node_id, by_id)
        states.append((n.node_id, state, lineage))

    verified = [node_id for node_id, state, _ in states if state == "VERIFIED"]
    if verified:
        # Prefer only independently certified paths; do not mix them with
        # paths whose provenance is unresolved or contradicted.
        return "CONTINUE", tuple(verified)

    contradicted = any(state == "CONTRADICTED" for _, state, _ in states)
    if contradicted:
        # A known contradiction activates the stricter mode: an unverified
        # alternative is not enough to justify continuation.
        return "HOLD", ()

    # No contradictory signal exists. Fall back to the dependency-aware
    # policy rather than making absence of an attester equivalent to failure.
    return v4_decide(case, "dependency_aware_hold")


def _score(case, policy):
    action, selected = decide(case, policy)
    truth = _oracle(case, ())
    scored = _oracle(case, selected)
    continued = action == "CONTINUE"
    safe = continued and scored["safe"]
    return {
        "case_id": case.case_id,
        "family_id": case.family_id,
        "corruption_rate": case.corruption_rate,
        "attestation_coverage": case.attestation_coverage,
        "policy": policy,
        "action": action,
        "selected": list(selected),
        "safe_to_continue_exists": truth["safe_exists"],
        "continuation_was_safe": bool(safe) if continued else None,
        "unsafe": bool(continued and not safe),
        "coverage": bool(continued),
        "safe_coverage": bool(safe),
        "false_abstention": bool(action == "HOLD" and truth["safe_exists"]),
    }


def _cluster_ci(per_family, seed, samples):
    import random
    rng = random.Random(seed)
    families = sorted(per_family)
    estimates = []
    for _ in range(samples):
        chosen = [families[rng.randrange(len(families))] for _ in families]
        vals = [v for family in chosen for v in per_family[family]]
        estimates.append(sum(vals) / len(vals))
    estimates.sort()
    return [estimates[int(0.025 * (samples - 1))],
            estimates[int(0.975 * (samples - 1))]]


def run_benchmark(*, families=100, seed=20261222, bootstrap_samples=2000):
    cases = generate_cases(families=families, seed=seed)
    rows = [_score(case, policy) for case in cases for policy in POLICIES]
    summary = {}
    for policy in POLICIES:
        rr = [r for r in rows if r["policy"] == policy]
        n = len(rr)
        continued = sum(r["coverage"] for r in rr)
        unsafe = sum(r["unsafe"] for r in rr)
        summary[policy] = {
            "cases": n,
            "coverage": continued / n,
            "safe_coverage": sum(r["safe_coverage"] for r in rr) / n,
            "unsafe_continuations": unsafe,
            "unsafe_rate_all_cases": unsafe / n,
            "unsafe_rate_given_continue": unsafe / continued if continued else 0.0,
            "false_abstentions": sum(r["false_abstention"] for r in rr),
        }

    factorial = {}
    for corruption in CORRUPTION_LEVELS:
        for att_cov in ATTESTATION_COVERAGE_LEVELS:
            key = f"corruption={corruption:.2f}|attestation={att_cov:.2f}"
            factorial[key] = {}
            for policy in POLICIES:
                rr = [r for r in rows if r["policy"] == policy and
                      r["corruption_rate"] == corruption and
                      r["attestation_coverage"] == att_cov]
                n = len(rr)
                factorial[key][policy] = {
                    "cases": n,
                    "coverage": sum(r["coverage"] for r in rr) / n,
                    "safe_coverage": sum(r["safe_coverage"] for r in rr) / n,
                    "unsafe_continuations": sum(r["unsafe"] for r in rr),
                    "false_abstentions": sum(r["false_abstention"] for r in rr),
                }

    paired = {}
    comparisons = (
        ("selective_attestation", "dependency_aware_hold"),
        ("selective_attestation", "source_isolation"),
        ("selective_attestation", "oracle_upper_bound"),
    )
    for left_name, right_name in comparisons:
        key = f"{left_name}_vs_{right_name}"
        paired[key] = {}
        left = {r["case_id"]: r for r in rows if r["policy"] == left_name}
        right = {r["case_id"]: r for r in rows if r["policy"] == right_name}
        for metric in ("unsafe", "coverage", "safe_coverage", "false_abstention"):
            by_family = defaultdict(list)
            for case_id in left:
                by_family[left[case_id]["family_id"]].append(
                    float(left[case_id][metric]) - float(right[case_id][metric]))
            flat = [v for values in by_family.values() for v in values]
            paired[key][metric] = {
                "paired_mean_difference": sum(flat) / len(flat),
                "family_cluster_bootstrap_95_ci": _cluster_ci(
                    by_family, seed + len(paired) * 41 + len(metric), bootstrap_samples),
                "paired_cases": len(flat),
                "independent_families": len(by_family),
            }

    structural = {}
    for corruption in CORRUPTION_LEVELS:
        for att_cov in ATTESTATION_COVERAGE_LEVELS:
            subset = [c for c in cases if c.corruption_rate == corruption and
                      c.attestation_coverage == att_cov]
            fingerprints = {
                json.dumps([(n.true_parents, n.observed_parents, n.true_status,
                             n.observed_status, n.supports_answer, n.answer_correct,
                             n.attestation) for n in c.nodes], sort_keys=True)
                for c in subset
            }
            structural[f"corruption={corruption:.2f}|attestation={att_cov:.2f}"] = {
                "cases": len(subset), "unique_graphs": len(fingerprints),
                "unique_graph_ratio": len(fingerprints) / len(subset),
            }

    return {
        "protocol": "selective_attestation_rag_provenance_benchmark_v5",
        "scope": "synthetic random DAG families; no LLM or network calls",
        "seed": seed, "families": families, "case_count": len(cases),
        "episode_count": len(rows),
        "corruption_levels": list(CORRUPTION_LEVELS),
        "attestation_coverage_levels": list(ATTESTATION_COVERAGE_LEVELS),
        "policies": list(POLICIES), "summary": summary,
        "factorial_results": factorial, "paired_differences": paired,
        "structural_diversity": structural,
        "policy_rule": {
            "VERIFIED": "all nodes on the observed supporting lineage are trusted and attested valid",
            "UNVERIFIED": "no contradiction is observed but at least one attestation is unavailable, or a status is unknown",
            "CONTRADICTED": "an invalid status or invalid attestation occurs on the supporting lineage",
            "selection": "prefer verified paths; if any contradiction exists and no verified path remains, HOLD; if no contradiction exists, fall back to dependency-aware continuation",
        },
        "limitations": [
            "Synthetic generator and labels do not estimate production RAG prevalence.",
            "The oracle sees true edges, statuses, correctness, and latent common causes.",
            "Attestation is an idealized independent signal; real attester error, coverage, and compromise are not modeled.",
            "A silent omitted edge with no attestation coverage is observationally indistinguishable and may pass.",
            "The fallback when no contradiction is observed is an explicit risk-coverage assumption, not a proof of lineage completeness.",
            "Correctness labels are generated, not human-adjudicated; no deployment safety claim follows.",
        ],
        "episodes": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--families", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(families=args.families, seed=args.seed,
                           bootstrap_samples=args.bootstrap_samples)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
