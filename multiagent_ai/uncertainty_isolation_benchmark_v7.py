"""Dual-ground-truth RAG provenance benchmark v7.

Separates oracle-ground-truth safety from whether an abstention was warranted
under the information actually observable to the policy. Synthetic only.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from multiagent_ai.uncertainty_isolation_benchmark_v4 import (
    generate_cases, _index, _ancestors, _oracle,
)
from multiagent_ai.uncertainty_isolation_benchmark_v6 import (
    POLICIES, decide, _structural_cases,
)


def _observable_path_admissible(node_id, by_id):
    """Observed gate: trusted status throughout; no explicit invalid attestation.

    Unavailable attestation is not a contradiction. It means UNVERIFIED, not
    VERIFIED. This predicate is an operational admissibility criterion, not
    proof that the underlying evidence is actually correct or independent.
    """
    lineage = {node_id} | _ancestors(node_id, by_id)
    return all(
        by_id[x].observed_status == "trusted" and
        by_id[x].attestation != "invalid"
        for x in lineage
    )


def observable_support_exists(case):
    by_id = _index(case)
    return any(
        n.supports_answer and _observable_path_admissible(n.node_id, by_id)
        for n in case.nodes
    )


def _score(case, policy):
    action, selected = decide(case, policy)
    truth = _oracle(case, ())
    scored = _oracle(case, selected)
    by_id = _index(case)
    observed_exists = observable_support_exists(case)
    selected_observable_admissible = bool(selected) and all(
        _observable_path_admissible(node_id, by_id) for node_id in selected
    )
    continued = action == "CONTINUE"
    oracle_safe = continued and scored["safe"]
    oracle_unsafe = continued and not scored["safe"]
    operational_false_abstention = action == "HOLD" and observed_exists
    justified_abstention = action == "HOLD" and not observed_exists
    unsupported_continuation = continued and not selected_observable_admissible
    operational_applicable = policy != "oracle_upper_bound"

    scenario = next(
        (name for name in (
            "independent-conflict", "shared-conflict",
            "unknown-status", "multiple-unverified"
        ) if case.case_id.endswith(name)),
        "factorial",
    )
    return {
        "case_id": case.case_id,
        "family_id": case.family_id,
        "corruption_rate": case.corruption_rate,
        "attestation_coverage": case.attestation_coverage,
        "scenario": scenario,
        "policy": policy,
        "action": action,
        "selected": list(selected),

        # Ground truth, which is not available to the policy.
        "oracle_safe_continuation_exists": truth["safe_exists"],
        "oracle_continuation_was_safe": bool(oracle_safe) if continued else None,
        "oracle_unsafe_continuation": bool(oracle_unsafe),
        "oracle_false_abstention": bool(action == "HOLD" and truth["safe_exists"]),

        # Observable information only. This is a gate/admissibility criterion,
        # not a claim that the selected evidence is truly correct.
        "observable_admissible_support_exists": bool(observed_exists),
        "selected_paths_observably_admissible": bool(selected_observable_admissible),
        "operational_metrics_applicable": operational_applicable,
        "operational_false_abstention": bool(operational_false_abstention) if operational_applicable else None,
        "justified_abstention": bool(justified_abstention) if operational_applicable else None,
        "unsupported_continuation": bool(unsupported_continuation) if operational_applicable else None,

        "coverage": bool(continued),
        "oracle_safe_coverage": bool(oracle_safe),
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
    return [
        estimates[int(0.025 * (samples - 1))],
        estimates[int(0.975 * (samples - 1))],
    ]


def _aggregate(rows):
    n = len(rows)
    continued = sum(r["coverage"] for r in rows)
    return {
        "cases": n,
        "coverage": continued / n if n else 0.0,
        "oracle_safe_coverage": sum(r["oracle_safe_coverage"] for r in rows) / n if n else 0.0,
        "oracle_unsafe_continuations": sum(r["oracle_unsafe_continuation"] for r in rows),
        "oracle_unsafe_rate_all_cases": sum(r["oracle_unsafe_continuation"] for r in rows) / n if n else 0.0,
        "oracle_unsafe_rate_given_continue": (
            sum(r["oracle_unsafe_continuation"] for r in rows) / continued if continued else 0.0
        ),
        "oracle_false_abstentions": sum(r["oracle_false_abstention"] for r in rows),
        "observable_admissible_support_cases": sum(r["observable_admissible_support_exists"] for r in rows),
        "operational_metrics_applicable_cases": sum(r["operational_metrics_applicable"] for r in rows),
        "operational_false_abstentions": sum(r["operational_false_abstention"] for r in rows if r["operational_false_abstention"] is not None),
        "justified_abstentions": sum(r["justified_abstention"] for r in rows if r["justified_abstention"] is not None),
        "unsupported_continuations": sum(r["unsupported_continuation"] for r in rows if r["unsupported_continuation"] is not None),
    }


def run_benchmark(*, families=100, seed=20261222, bootstrap_samples=2000):
    base = generate_cases(families=families, seed=seed)
    structural = _structural_cases(families)
    cases = base + structural
    rows = [_score(case, policy) for case in cases for policy in POLICIES]

    summary = {
        policy: _aggregate([r for r in rows if r["policy"] == policy])
        for policy in POLICIES
    }
    by_scenario = {}
    for scenario in sorted({r["scenario"] for r in rows}):
        by_scenario[scenario] = {
            policy: _aggregate([
                r for r in rows if r["scenario"] == scenario and r["policy"] == policy
            ])
            for policy in POLICIES
        }

    paired = {}
    comparisons = (
        ("selective_pathwise_v6", "selective_attestation_v5"),
        ("selective_pathwise_v6", "dependency_aware_hold"),
        ("selective_pathwise_v6", "oracle_upper_bound"),
    )
    metrics = (
        "oracle_unsafe_continuation",
        "coverage",
        "oracle_safe_coverage",
        "oracle_false_abstention",
        "operational_false_abstention",
        "justified_abstention",
        "unsupported_continuation",
    )
    for left_name, right_name in comparisons:
        key = f"{left_name}_vs_{right_name}"
        paired[key] = {}
        left = {r["case_id"]: r for r in rows if r["policy"] == left_name}
        right = {r["case_id"]: r for r in rows if r["policy"] == right_name}
        for metric in metrics:
            if metric in ("operational_false_abstention", "justified_abstention", "unsupported_continuation") and right_name == "oracle_upper_bound":
                continue
            by_family = defaultdict(list)
            for case_id in left:
                by_family[left[case_id]["family_id"]].append(
                    float(left[case_id][metric]) - float(right[case_id][metric])
                )
            flat = [v for values in by_family.values() for v in values]
            paired[key][metric] = {
                "paired_mean_difference": sum(flat) / len(flat),
                "family_cluster_bootstrap_95_ci": _cluster_ci(
                    by_family,
                    seed + len(paired) * 47 + len(metric),
                    bootstrap_samples,
                ),
                "paired_cases": len(flat),
                "independent_families": len(by_family),
            }

    return {
        "protocol": "dual_ground_truth_rag_provenance_benchmark_v7",
        "scope": "synthetic v4 factorial DAG families plus v6 structural fixtures; no LLM or network calls",
        "seed": seed,
        "families": families,
        "base_case_count": len(base),
        "structural_case_count": len(structural),
        "case_count": len(cases),
        "episode_count": len(rows),
        "policies": list(POLICIES),
        "summary": summary,
        "scenario_results": by_scenario,
        "paired_differences": paired,
        "metric_definitions": {
            "oracle_safe_continuation_exists": "At least one actually safe supporting path exists according to true edges/status/correctness and no latent common cause.",
            "oracle_false_abstention": "HOLD despite an actually safe path existing in ground truth; this can penalize a policy for uncertainty it cannot resolve.",
            "observable_admissible_support_exists": "At least one supporting path has trusted observed status throughout its observed ancestry and no explicitly invalid attestation; unavailable attestations are allowed but remain unverified.",
            "operational_false_abstention": "HOLD despite an observable-admissible support path existing under the declared observed gate.",
            "justified_abstention": "HOLD when no observable-admissible support path exists under the declared observed gate.",
            "unsupported_continuation": "CONTINUE while at least one selected path violates the declared observed gate.",
            "oracle_unsafe_continuation": "CONTINUE where the selected evidence is not actually safe according to ground truth.",
            "oracle_safe_coverage": "Fraction of all cases in which the policy continues and its selected evidence is actually safe.",
        },
        "observable_gate": {
            "required": "observed_status == trusted for every node on candidate's observed ancestry",
            "forbidden": "attestation == invalid anywhere on candidate's observed ancestry",
            "unavailable_attestation": "allowed as UNVERIFIED, not treated as proof of correctness",
            "warning": "This operational gate does not establish semantic correctness, causal independence, or completeness of the observed graph.",
        },
        "bootstrap_method": "paired family-cluster percentile bootstrap; all cases within a sampled graph family are resampled together",
        "limitations": [
            "All graph structures, corruption labels, and answer correctness labels are synthetic.",
            "The oracle sees true edges, statuses, correctness, and latent common causes; policies see observed metadata only.",
            "Observable admissibility is a declared operational gate, not a proof of actual safety.",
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
    result = run_benchmark(
        families=args.families,
        seed=args.seed,
        bootstrap_samples=args.bootstrap_samples,
    )
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
