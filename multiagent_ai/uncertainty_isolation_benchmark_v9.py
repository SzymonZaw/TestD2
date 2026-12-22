"""Diagnostics for the v8 provenance uncertainty score (v9).

Synthetic diagnostic only. Separates candidate-level discrimination from
case-level selected-set risk and uses graph-family bootstrap bounds in
calibration as well as held-out comparisons.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from multiagent_ai.uncertainty_isolation_benchmark_v4 import (
    generate_cases, _oracle,
)
from multiagent_ai.uncertainty_isolation_benchmark_v8 import _eligible_candidates
from multiagent_ai.uncertainty_isolation_benchmark_v6 import _structural_cases

TARGET_RISKS = (0.05, 0.10, 0.20)


def _candidate_rows(cases):
    rows = []
    for case in cases:
        for node_id, score in _eligible_candidates(case):
            truth = _oracle(case, (node_id,))
            rows.append({
                "case_id": case.case_id, "family_id": case.family_id,
                "node_id": node_id, "score": float(score),
                "unsafe": not bool(truth["safe"]),
            })
    return rows


def _family_bootstrap_upper(rows, *, family_key, unsafe_key, denom_key=None,
                            seed=0, samples=2000):
    """One-sided 95% percentile upper bound for a pooled rate, resampling families."""
    grouped = defaultdict(lambda: [0, 0])
    for row in rows:
        grouped[row[family_key]][0] += int(bool(row[unsafe_key]))
        grouped[row[family_key]][1] += 1 if denom_key is None else int(bool(row[denom_key]))
    families = sorted(grouped)
    if not families:
        return 1.0
    rng = random.Random(seed)
    estimates = []
    for _ in range(samples):
        unsafe = denom = 0
        for _ in families:
            u, n = grouped[families[rng.randrange(len(families))]]
            unsafe += u
            denom += n
        estimates.append(unsafe / denom if denom else 1.0)
    estimates.sort()
    return estimates[min(len(estimates) - 1, int(0.95 * (len(estimates) - 1)))]


def _case_rows(cases, threshold):
    rows = []
    for case in cases:
        candidates = [(node_id, score) for node_id, score in _eligible_candidates(case)
                      if score <= threshold]
        selected = tuple(node_id for node_id, _ in candidates)
        truth = _oracle(case, ())
        scored = _oracle(case, selected)
        continued = bool(selected)
        rows.append({
            "case_id": case.case_id, "family_id": case.family_id,
            "continued": continued,
            "unsafe": bool(continued and not scored["safe"]),
            "safe_exists": bool(truth["safe_exists"]),
            "false_abstention": bool(not continued and truth["safe_exists"]),
            "selected_count": len(selected),
        })
    return rows


def _case_risk_upper(rows, *, seed, samples):
    continued = [r for r in rows if r["continued"]]
    if not continued:
        return 1.0
    return _family_bootstrap_upper(
        rows, family_key="family_id", unsafe_key="unsafe",
        denom_key="continued", seed=seed, samples=samples,
    )


def _candidate_risk_upper(rows, *, seed, samples):
    return _family_bootstrap_upper(
        rows, family_key="family_id", unsafe_key="unsafe",
        seed=seed, samples=samples,
    )


def _candidate_bins(rows, *, seed, samples):
    bins = defaultdict(list)
    for row in rows:
        bins[row["score"]].append(row)
    result = []
    for score in sorted(bins):
        group = bins[score]
        unsafe = sum(r["unsafe"] for r in group)
        result.append({
            "score": score, "candidates": len(group),
            "families": len({r["family_id"] for r in group}),
            "unsafe": unsafe, "unsafe_rate": unsafe / len(group),
            "family_cluster_bootstrap_upper_95": _candidate_risk_upper(
                group, seed=seed + int(score * 10000), samples=samples),
        })
    return result


def _calibrate(cases, target, *, min_observations, samples, seed, level):
    candidate_rows = _candidate_rows(cases)
    scores = sorted({r["score"] for r in candidate_rows})
    accepted = []
    for cutoff in scores:
        if level == "candidate":
            selected = [r for r in candidate_rows if r["score"] <= cutoff]
            n = len(selected)
            upper = _candidate_risk_upper(selected, seed=seed + int(cutoff * 1000), samples=samples)
        elif level == "case":
            selected = _case_rows(cases, cutoff)
            continued = [r for r in selected if r["continued"]]
            n = len(continued)
            upper = _case_risk_upper(selected, seed=seed + int(cutoff * 1000), samples=samples)
        else:
            raise ValueError(level)
        if n >= min_observations and upper <= target:
            accepted.append((cutoff, n, upper))
    if not accepted:
        return {"threshold": -1.0, "calibration_status": "no_cutoff_met_family_bootstrap_budget",
                "minimum_observations": min_observations, "risk_level": level}
    cutoff, n, upper = accepted[-1]
    return {"threshold": cutoff, "calibration_status": "calibrated",
            "minimum_observations": min_observations, "risk_level": level,
            "calibration_observations": n, "family_bootstrap_upper_95": upper}


def _summarize_cases(rows):
    n = len(rows)
    continued = [r for r in rows if r["continued"]]
    unsafe = sum(r["unsafe"] for r in continued)
    return {
        "cases": n, "continued_cases": len(continued),
        "coverage": len(continued) / n if n else 0.0,
        "unsafe_continuations": unsafe,
        "unsafe_rate_given_continue": unsafe / len(continued) if continued else 0.0,
        "oracle_safe_coverage": sum(r["continued"] and not r["unsafe"] for r in rows) / n if n else 0.0,
        "oracle_false_abstentions": sum(r["false_abstention"] for r in rows),
        "mean_selected_candidates_when_continue": (
            sum(r["selected_count"] for r in continued) / len(continued) if continued else 0.0
        ),
    }


def run_diagnostic(*, train_families=300, test_families=300, seed=20261222,
                   bootstrap_samples=1000, min_observations=30):
    train = generate_cases(families=train_families, seed=seed)
    test_base = generate_cases(families=test_families, seed=seed + 1000003)
    test = test_base + _structural_cases(test_families)
    # Namespace IDs explicitly; accidental overlap is a hard failure.
    train_ids = {f"train-{c.family_id}" for c in train}
    test_ids = {f"test-{c.family_id}" for c in test}
    assert train_ids.isdisjoint(test_ids)

    train = [type(c)(f"train-{c.case_id}", f"train-{c.family_id}",
                     c.corruption_rate, c.attestation_coverage, c.nodes,
                     c.latent_common_cause) for c in train]
    test = [type(c)(f"test-{c.case_id}", f"test-{c.family_id}",
                    c.corruption_rate, c.attestation_coverage, c.nodes,
                    c.latent_common_cause) for c in test]

    train_candidates = _candidate_rows(train)
    test_candidates = _candidate_rows(test)
    bins_train = _candidate_bins(train_candidates, seed=seed, samples=bootstrap_samples)
    bins_test = _candidate_bins(test_candidates, seed=seed + 17, samples=bootstrap_samples)

    calibrations = {}
    frontier = []
    for target in TARGET_RISKS:
        cand = _calibrate(train, target, min_observations=min_observations,
                          samples=bootstrap_samples, seed=seed + int(target * 1000),
                          level="candidate")
        case = _calibrate(train, target, min_observations=min_observations,
                          samples=bootstrap_samples, seed=seed + int(target * 1000) + 71,
                          level="case")
        calibrations[str(target)] = {"candidate_level": cand, "case_level": case}
        for label, cal in (("candidate_level", cand), ("case_level", case)):
            threshold = cal["threshold"]
            rows = _case_rows(test, threshold)
            frontier.append({
                "target_risk": target, "calibration_level": label,
                "calibration": cal, "test": _summarize_cases(rows),
                "test_family_bootstrap_unsafe_upper_95": _case_risk_upper(
                    rows, seed=seed + int(target * 10000) + (0 if label == "candidate_level" else 1),
                    samples=bootstrap_samples),
            })

    # Evaluate fixed score cutoffs on both splits, independent of calibration.
    all_scores = sorted({r["score"] for r in train_candidates + test_candidates})
    fixed_cutoffs = []
    for cutoff in all_scores:
        fixed_cutoffs.append({
            "threshold": cutoff,
            "train": _summarize_cases(_case_rows(train, cutoff)),
            "test": _summarize_cases(_case_rows(test, cutoff)),
        })

    return {
        "protocol": "provenance_score_discrimination_and_case_risk_diagnostic_v9",
        "scope": "synthetic; disjoint graph-family calibration/test splits; no LLM or network calls",
        "seed": seed, "train_family_count": train_families,
        "test_family_count": test_families,
        "train_case_count": len(train), "test_factorial_case_count": len(test_base),
        "test_structural_case_count": len(test) - len(test_base),
        "test_case_count": len(test), "family_split_ids_disjoint": True,
        "candidate_score_definition": "fraction of nodes in observed candidate ancestry with unavailable attestation; non-trusted status or invalid attestation excludes candidate",
        "candidate_score_bins": {"train": bins_train, "test": bins_test},
        "calibration": calibrations,
        "risk_coverage_frontier": frontier,
        "fixed_cutoff_train_test_comparison": fixed_cutoffs,
        "interpretation": [
            "Candidate-level risk and case-level selected-set risk are distinct estimands.",
            "All confidence bounds resample whole graph families, retaining within-family dependence.",
            "A monotonic score-risk relationship and train/test transfer must be inspected; thresholds alone are insufficient.",
            "The oracle labels and graph generator are synthetic; this is not evidence of real-world calibration.",
            "Multiple selected paths are evaluated jointly at case level; candidate-level bounds do not imply set-level guarantees.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-families", type=int, default=300)
    parser.add_argument("--test-families", type=int, default=300)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--bootstrap-samples", type=int, default=1000)
    parser.add_argument("--min-observations", type=int, default=30)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_diagnostic(train_families=args.train_families,
                            test_families=args.test_families, seed=args.seed,
                            bootstrap_samples=args.bootstrap_samples,
                            min_observations=args.min_observations)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
