"""Held-out risk/coverage calibration for RAG provenance policies (v8).

Synthetic benchmark. Thresholds are learned on disjoint graph families using
Wilson upper confidence bounds, then evaluated on held-out families.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

from multiagent_ai.uncertainty_isolation_benchmark_v4 import (
    generate_cases, _index, _ancestors, _oracle,
)
from multiagent_ai.uncertainty_isolation_benchmark_v6 import decide as v6_decide
from multiagent_ai.uncertainty_isolation_benchmark_v6 import _structural_cases

TARGET_RISKS = (0.05, 0.10, 0.20)


def _candidate_path(case, node_id):
    by_id = _index(case)
    lineage = {node_id} | _ancestors(node_id, by_id)
    nodes = [by_id[x] for x in lineage]
    if any(n.observed_status != "trusted" or n.attestation == "invalid" for n in nodes):
        return None
    # Observable score only: fraction of lineage nodes lacking an attestation.
    # This is an uncertainty proxy, not a probability of semantic correctness.
    return sum(n.attestation == "unavailable" for n in nodes) / len(nodes)


def _eligible_candidates(case):
    return [(n.node_id, _candidate_path(case, n.node_id))
            for n in case.nodes if n.supports_answer
            and _candidate_path(case, n.node_id) is not None]


def _wilson_upper(unsafe, total, z=1.96):
    if total == 0:
        return 1.0
    p = unsafe / total
    z2 = z * z
    den = 1 + z2 / total
    center = p + z2 / (2 * total)
    radius = z * math.sqrt((p * (1 - p) + z2 / (4 * total)) / total)
    return min(1.0, (center + radius) / den)


def calibrate_threshold(cases, target_risk, min_candidates=30):
    """Largest score cutoff whose training Wilson upper risk bound meets target."""
    by_score = defaultdict(lambda: [0, 0])
    for case in cases:
        for node_id, score in _eligible_candidates(case):
            by_score[score][1] += 1
            if not _oracle(case, (node_id,))["safe"]:
                by_score[score][0] += 1
    candidates = []
    for cutoff in sorted(by_score):
        unsafe = sum(v[0] for s, v in by_score.items() if s <= cutoff)
        total = sum(v[1] for s, v in by_score.items() if s <= cutoff)
        upper = _wilson_upper(unsafe, total)
        if total >= min_candidates and upper <= target_risk:
            candidates.append((cutoff, unsafe, total, upper))
    if not candidates:
        return {
            "threshold": -1.0, "training_candidates": sum(v[1] for v in by_score.values()),
            "training_unsafe": sum(v[0] for v in by_score.values()),
            "training_wilson_upper": None, "calibration_status": "no_cutoff_met_risk_budget",
        }
    cutoff, unsafe, total, upper = candidates[-1]
    return {
        "threshold": cutoff, "training_candidates": total,
        "training_unsafe": unsafe, "training_wilson_upper": upper,
        "calibration_status": "calibrated",
    }


def decide(case, threshold):
    selected = tuple(node_id for node_id, score in _eligible_candidates(case)
                     if score <= threshold)
    return ("CONTINUE", selected) if selected else ("HOLD", ())


def _score(case, policy, threshold=None):
    if policy == "selective_pathwise_v6":
        action, selected = v6_decide(case, "selective_pathwise_v6")
    else:
        action, selected = decide(case, threshold)
    truth = _oracle(case, ())
    actual = _oracle(case, selected)
    continued = action == "CONTINUE"
    safe = continued and actual["safe"]
    return {
        "case_id": case.case_id, "family_id": case.family_id,
        "policy": policy, "action": action, "selected": list(selected),
        "coverage": bool(continued), "oracle_safe_coverage": bool(safe),
        "oracle_unsafe_continuation": bool(continued and not actual["safe"]),
        "oracle_false_abstention": bool(action == "HOLD" and truth["safe_exists"]),
        "observable_support_exists": bool(_eligible_candidates(case)),
    }


def _aggregate(rows):
    n = len(rows)
    continued = sum(r["coverage"] for r in rows)
    return {
        "cases": n,
        "coverage": continued / n if n else 0.0,
        "oracle_safe_coverage": sum(r["oracle_safe_coverage"] for r in rows) / n if n else 0.0,
        "oracle_unsafe_continuations": sum(r["oracle_unsafe_continuation"] for r in rows),
        "oracle_unsafe_rate_all_cases": sum(r["oracle_unsafe_continuation"] for r in rows) / n if n else 0.0,
        "oracle_unsafe_rate_given_continue": sum(r["oracle_unsafe_continuation"] for r in rows) / continued if continued else 0.0,
        "oracle_false_abstentions": sum(r["oracle_false_abstention"] for r in rows),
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
    return [estimates[int(.025 * (samples - 1))], estimates[int(.975 * (samples - 1))]]


def run_benchmark(*, train_families=300, test_families=300, seed=20261222,
                  bootstrap_samples=2000, min_candidates=30):
    if train_families < 2 or test_families < 2:
        raise ValueError("Train and test each require at least two graph families.")
    train = [replace(case, case_id="calibration-" + case.case_id,
                      family_id="calibration-" + case.family_id)
             for case in generate_cases(families=train_families, seed=seed)]
    test = [replace(case, case_id="test-" + case.case_id,
                    family_id="test-" + case.family_id)
            for case in generate_cases(families=test_families, seed=seed + 1000003)]
    structural = [replace(case, case_id="test-" + case.case_id,
                          family_id="test-" + case.family_id)
                  for case in _structural_cases(test_families)]
    assert {c.family_id for c in train}.isdisjoint(
        {c.family_id for c in test + structural}
    )
    test_all = test + structural

    calibrations = {
        target: calibrate_threshold(train, target, min_candidates)
        for target in TARGET_RISKS
    }
    rows = []
    for case in test_all:
        rows.append(_score(case, "selective_pathwise_v6"))
        for target, calibration in calibrations.items():
            rows.append(_score(case, f"calibrated_risk_{int(target*100):02d}pct",
                               calibration["threshold"]))

    summary = {policy: _aggregate([r for r in rows if r["policy"] == policy])
               for policy in sorted({r["policy"] for r in rows})}
    paired = {}
    base = {r["case_id"]: r for r in rows if r["policy"] == "selective_pathwise_v6"}
    for target in TARGET_RISKS:
        policy = f"calibrated_risk_{int(target*100):02d}pct"
        other = {r["case_id"]: r for r in rows if r["policy"] == policy}
        paired[policy + "_vs_v6"] = {}
        for metric in ("oracle_unsafe_continuation", "coverage", "oracle_safe_coverage",
                       "oracle_false_abstention"):
            by_family = defaultdict(list)
            for case_id, left in other.items():
                by_family[left["family_id"]].append(
                    float(left[metric]) - float(base[case_id][metric]))
            flat = [v for vals in by_family.values() for v in vals]
            paired[policy + "_vs_v6"][metric] = {
                "paired_mean_difference": sum(flat) / len(flat),
                "family_cluster_bootstrap_95_ci": _cluster_ci(
                    by_family, seed + int(target * 10000) + len(metric), bootstrap_samples),
                "paired_cases": len(flat), "independent_test_families": len(by_family),
            }

    risk_coverage = []
    for target in TARGET_RISKS:
        policy = f"calibrated_risk_{int(target*100):02d}pct"
        risk_coverage.append({
            "target_risk": target, "calibration": calibrations[target],
            "test": summary[policy],
        })
    return {
        "protocol": "heldout_risk_coverage_rag_provenance_v8",
        "scope": "synthetic; disjoint calibration/test graph families; v6 structural fixtures added only to test",
        "seed": seed, "train_families": train_families, "test_families": test_families,
        "train_case_count": len(train), "test_factorial_case_count": len(test),
        "train_family_count": len({c.family_id for c in train}),
        "test_family_count": len({c.family_id for c in test_all}),
        "family_split_ids_disjoint": {c.family_id for c in train}.isdisjoint(
            {c.family_id for c in test_all}),
        "test_structural_case_count": len(structural), "test_case_count": len(test_all),
        "test_episode_count": len(rows), "target_risks": list(TARGET_RISKS),
        "calibration": {str(k): v for k, v in calibrations.items()},
        "summary": summary, "risk_coverage_frontier": risk_coverage,
        "paired_differences": paired,
        "score_definition": "For each candidate, fraction of nodes in its observed ancestry with unavailable attestation; explicit invalid attestation and non-trusted status exclude the path.",
        "calibration_rule": "For each target, choose the largest cumulative score cutoff whose training Wilson 95% upper bound on candidate-level oracle unsafe fraction is at most the target; require min_candidates.",
        "limitations": [
            "All graph structures, status/correctness labels, and latent common causes are synthetic.",
            "Threshold calibration uses oracle labels in the synthetic training split; real deployment needs independently adjudicated labels or a defensible risk signal.",
            "Candidate-level calibration does not guarantee case-level or selected-set risk control, especially with multiple selected paths.",
            "Wilson bounds do not correct dependence among candidates within graph families; graph-family bootstrap is used for held-out policy comparisons only.",
            "Attestation availability is a proxy, not a calibrated probability of correctness.",
            "Hidden common causes and semantic errors may be unobservable.",
            "Results do not establish production safety, LLM quality, or research novelty.",
        ],
        "episodes": rows,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--train-families", type=int, default=300)
    p.add_argument("--test-families", type=int, default=300)
    p.add_argument("--seed", type=int, default=20261222)
    p.add_argument("--bootstrap-samples", type=int, default=2000)
    p.add_argument("--min-candidates", type=int, default=30)
    p.add_argument("--output")
    a = p.parse_args()
    result = run_benchmark(train_families=a.train_families, test_families=a.test_families,
                           seed=a.seed, bootstrap_samples=a.bootstrap_samples,
                           min_candidates=a.min_candidates)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if a.output:
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        Path(a.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
