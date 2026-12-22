"""Pathwise selective-attestation RAG provenance benchmark v6.

Synthetic only. Reuses v4 factorial DAG families and adds paired structural
fixtures for independent versus shared-ancestor contradictions.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from multiagent_ai.uncertainty_isolation_benchmark_v4 import (
    CORRUPTION_LEVELS, ATTESTATION_COVERAGE_LEVELS, Case, Node,
    generate_cases, _index, _ancestors, _true_safe, _oracle,
)
from multiagent_ai.uncertainty_isolation_benchmark_v5 import decide as v5_decide

POLICIES = (
    "dependency_aware_hold",
    "selective_attestation_v5",
    "selective_pathwise_v6",
    "oracle_upper_bound",
)


def _classify_path(node_id, by_id):
    """Classify one candidate's observed ancestry, not the whole candidate set."""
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
    if policy == "dependency_aware_hold":
        from multiagent_ai.uncertainty_isolation_benchmark_v4 import decide as v4_decide
        return v4_decide(case, "dependency_aware_hold")
    if policy == "selective_attestation_v5":
        return v5_decide(case, "selective_attestation")
    if policy == "oracle_upper_bound":
        by_id = _index(case)
        memo = {}
        selected = tuple(
            n.node_id for n in case.nodes
            if n.supports_answer and _true_safe(n.node_id, by_id, memo)
        )
        if case.latent_common_cause:
            return "HOLD", ()
        return ("CONTINUE", selected) if selected else ("HOLD", ())
    if policy != "selective_pathwise_v6":
        raise ValueError(policy)

    by_id = _index(case)
    supports = [n for n in case.nodes if n.supports_answer]
    verified, unverified = [], []
    for candidate in supports:
        state, lineage = _classify_path(candidate.node_id, by_id)
        path_nodes = [by_id[x] for x in lineage]
        # Unknown status is not a trusted status. It remains ineligible even
        # when there is no explicit contradiction.
        trusted_status = all(n.observed_status == "trusted" for n in path_nodes)
        no_attestation_contradiction = all(n.attestation != "invalid" for n in path_nodes)
        if state == "CONTRADICTED" or not trusted_status or not no_attestation_contradiction:
            continue
        if state == "VERIFIED":
            verified.append(candidate.node_id)
        elif state == "UNVERIFIED":
            unverified.append(candidate.node_id)

    # Select at path level: a bad candidate does not veto a distinct viable
    # candidate. Shared bad ancestors occur in each descendant's own lineage
    # and therefore invalidate every affected path.
    selected = verified if verified else unverified
    if not selected:
        return "HOLD", ()
    return "CONTINUE", tuple(selected)


def _structural_cases(families):
    cases = []
    for i in range(families):
        fid = f"family-{i:04d}"
        # A contradicted candidate is independent of an unverified, otherwise
        # trusted alternative. V5 globally abstains; V6 can use the alternative.
        cases.append(Case(
            f"{fid}-independent-conflict", fid, 0.10, 0.0,
            (
                Node("bad-root", (), (), "invalid", "invalid", False, False, "invalid"),
                Node("bad-evidence", ("bad-root",), ("bad-root",), "trusted", "trusted", True, False, "valid"),
                Node("good-root", (), (), "trusted", "trusted", False, True, "unavailable"),
                Node("good-evidence", ("good-root",), ("good-root",), "trusted", "trusted", True, True, "unavailable"),
            ), False,
        ))
        # Both candidates share a contradicted ancestor. Pathwise filtering
        # must reject both; there is no safe support path.
        cases.append(Case(
            f"{fid}-shared-conflict", fid, 0.10, 1.0,
            (
                Node("shared-bad-root", (), (), "invalid", "invalid", False, False, "invalid"),
                Node("evidence-a", ("shared-bad-root",), ("shared-bad-root",), "trusted", "trusted", True, True, "valid"),
                Node("evidence-b", ("shared-bad-root",), ("shared-bad-root",), "trusted", "trusted", True, True, "valid"),
            ), False,
        ))
        # Unknown status is not equivalent to merely missing attestation.
        cases.append(Case(
            f"{fid}-unknown-status", fid, 0.10, 0.0,
            (
                Node("unknown-root", (), (), "trusted", "unknown", False, True, "unavailable"),
                Node("unknown-evidence", ("unknown-root",), ("unknown-root",), "trusted", "trusted", True, True, "unavailable"),
            ), False,
        ))
        # Multiple independent, trusted-status but unattested paths remain
        # eligible when no contradiction is observed.
        cases.append(Case(
            f"{fid}-multiple-unverified", fid, 0.0, 0.0,
            (
                Node("root-a", (), (), "trusted", "trusted", False, True, "unavailable"),
                Node("evidence-a", ("root-a",), ("root-a",), "trusted", "trusted", True, True, "unavailable"),
                Node("root-b", (), (), "trusted", "trusted", False, True, "unavailable"),
                Node("evidence-b", ("root-b",), ("root-b",), "trusted", "trusted", True, True, "unavailable"),
            ), False,
        ))
    return cases


def _score(case, policy):
    action, selected = decide(case, policy)
    truth = _oracle(case, ())
    scored = _oracle(case, selected)
    continued = action == "CONTINUE"
    safe = continued and scored["safe"]
    return {
        "case_id": case.case_id, "family_id": case.family_id,
        "corruption_rate": case.corruption_rate,
        "attestation_coverage": case.attestation_coverage,
        "scenario": next((name for name in ("independent-conflict", "shared-conflict", "unknown-status", "multiple-unverified") if case.case_id.endswith(name)), "factorial"),
        "policy": policy, "action": action, "selected": list(selected),
        "safe_to_continue_exists": truth["safe_exists"],
        "continuation_was_safe": bool(safe) if continued else None,
        "unsafe": bool(continued and not safe),
        "coverage": bool(continued), "safe_coverage": bool(safe),
        "false_abstention": bool(action == "HOLD" and truth["safe_exists"]),
    }


def _cluster_ci(per_family, seed, samples):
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
    base = generate_cases(families=families, seed=seed)
    cases = base + _structural_cases(families)
    rows = [_score(case, policy) for case in cases for policy in POLICIES]

    summary = {}
    for policy in POLICIES:
        rr = [r for r in rows if r["policy"] == policy]
        n = len(rr)
        continued = sum(r["coverage"] for r in rr)
        unsafe = sum(r["unsafe"] for r in rr)
        summary[policy] = {
            "cases": n, "coverage": continued / n,
            "safe_coverage": sum(r["safe_coverage"] for r in rr) / n,
            "unsafe_continuations": unsafe,
            "unsafe_rate_all_cases": unsafe / n,
            "unsafe_rate_given_continue": unsafe / continued if continued else 0.0,
            "false_abstentions": sum(r["false_abstention"] for r in rr),
        }

    scenarios = {}
    for scenario in sorted({r["scenario"] for r in rows}):
        scenarios[scenario] = {}
        for policy in POLICIES:
            rr = [r for r in rows if r["scenario"] == scenario and r["policy"] == policy]
            if not rr:
                continue
            n = len(rr); continued = sum(r["coverage"] for r in rr)
            scenarios[scenario][policy] = {
                "cases": n, "coverage": continued / n,
                "safe_coverage": sum(r["safe_coverage"] for r in rr) / n,
                "unsafe_continuations": sum(r["unsafe"] for r in rr),
                "false_abstentions": sum(r["false_abstention"] for r in rr),
            }

    paired = {}
    for left_name, right_name in (
        ("selective_pathwise_v6", "selective_attestation_v5"),
        ("selective_pathwise_v6", "dependency_aware_hold"),
        ("selective_pathwise_v6", "oracle_upper_bound"),
    ):
        key = f"{left_name}_vs_{right_name}"
        paired[key] = {}
        left = {r["case_id"]: r for r in rows if r["policy"] == left_name}
        right = {r["case_id"]: r for r in rows if r["policy"] == right_name}
        for metric in ("unsafe", "coverage", "safe_coverage", "false_abstention"):
            by_family = defaultdict(list)
            for case_id in left:
                by_family[left[case_id]["family_id"]].append(
                    float(left[case_id][metric]) - float(right[case_id][metric]))
            flat = [v for vals in by_family.values() for v in vals]
            paired[key][metric] = {
                "paired_mean_difference": sum(flat) / len(flat),
                "family_cluster_bootstrap_95_ci": _cluster_ci(
                    by_family, seed + len(paired) * 43 + len(metric), bootstrap_samples),
                "paired_cases": len(flat),
                "independent_families": len(by_family),
            }

    return {
        "protocol": "pathwise_selective_attestation_rag_provenance_benchmark_v6",
        "scope": "synthetic v4 factorial DAG families plus paired structural counterexamples; no LLM or network calls",
        "seed": seed, "families": families, "base_case_count": len(base),
        "structural_case_count": len(cases) - len(base), "case_count": len(cases),
        "episode_count": len(rows), "policies": list(POLICIES),
        "summary": summary, "scenario_results": scenarios,
        "paired_differences": paired,
        "policy_rule": {
            "path_classification": "classify each candidate using only its own observed ancestry",
            "reject": "reject a candidate if its path contains invalid status, invalid attestation, or any non-trusted status",
            "preference": "if any VERIFIED path remains, select VERIFIED paths; otherwise select eligible UNVERIFIED paths",
            "hold": "HOLD only when no eligible supporting path remains",
            "shared_ancestor": "a contradicted shared ancestor appears in each descendant path and therefore rejects all affected candidates",
            "latent_common_cause": "not inferred from distinct source IDs; remains an explicit unobservable risk",
        },
        "limitations": [
            "All graph structures, corruption labels, and answer correctness labels are synthetic.",
            "The oracle sees true edges, statuses, correctness, and latent common causes; policies see observed metadata only.",
            "Attestation is idealized; real verifier error, compromise, and correlated failures need separate experiments.",
            "A hidden common cause absent from observed provenance remains unidentifiable.",
            "Bootstrap intervals quantify generator-family variation, not production uncertainty.",
            "No LLM quality, production safety, or research novelty claim follows.",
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
        Path(args.output).write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
