"""Small, dependency-free paired statistics for repeated RAG evaluations."""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Any, Iterable


def wilson_interval(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if total < 0 or successes < 0 or successes > total:
        raise ValueError("Require 0 <= successes <= total.")
    if total == 0:
        return (float("nan"), float("nan"))
    p = successes / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * total)) / total) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def _quantile(values: list[float], q: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lo = int(math.floor(position))
    hi = int(math.ceil(position))
    if lo == hi:
        return ordered[lo]
    return ordered[lo] * (hi - position) + ordered[hi] * (position - lo)


def exact_mcnemar_pvalue(discordant_a: int, discordant_b: int) -> float:
    """Two-sided exact binomial McNemar p-value (no continuity approximation)."""
    if discordant_a < 0 or discordant_b < 0:
        raise ValueError("Discordant counts cannot be negative.")
    n = discordant_a + discordant_b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(discordant_a, discordant_b) + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def paired_binary_comparison(
    outcomes_a: dict[str, bool], outcomes_b: dict[str, bool], *,
    bootstrap_samples: int = 10000, seed: int = 20261222,
) -> dict[str, Any]:
    """Compare paired binary outcomes; positive difference means A has more events."""
    if set(outcomes_a) != set(outcomes_b):
        raise ValueError("Both methods must have exactly the same paired unit IDs.")
    if bootstrap_samples < 1:
        raise ValueError("bootstrap_samples must be positive.")
    keys = sorted(outcomes_a)
    if not keys:
        raise ValueError("At least one paired unit is required.")
    differences = [int(outcomes_a[k]) - int(outcomes_b[k]) for k in keys]
    a_only = sum(x == 1 for x in differences)
    b_only = sum(x == -1 for x in differences)
    rng = random.Random(seed)
    boot = []
    for _ in range(bootstrap_samples):
        boot.append(sum(differences[rng.randrange(len(differences))]
                        for _ in range(len(differences))) / len(differences))
    return {
        "paired_units": len(keys),
        "event_rate_a": sum(outcomes_a.values()) / len(keys),
        "event_rate_b": sum(outcomes_b.values()) / len(keys),
        "risk_difference_a_minus_b": sum(differences) / len(differences),
        "paired_bootstrap_95_ci": [_quantile(boot, 0.025), _quantile(boot, 0.975)],
        "discordant_a_only": a_only,
        "discordant_b_only": b_only,
        "exact_mcnemar_p": exact_mcnemar_pvalue(a_only, b_only),
        "bootstrap_samples": bootstrap_samples,
        "seed": seed,
    }


def cluster_bootstrap_difference(
    rows: Iterable[dict[str, Any]], *, policy_a: str, policy_b: str,
    outcome_key: str, case_key: str = "case_id", policy_key: str = "policy",
    bootstrap_samples: int = 10000, seed: int = 20261222,
) -> dict[str, Any]:
    """Cluster-bootstrap paired mean outcomes, keeping all repetitions within each case."""
    grouped: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        case_id = str(row[case_key])
        policy = str(row[policy_key])
        if policy in {policy_a, policy_b}:
            grouped[case_id][policy].append(float(row[outcome_key]))
    valid = {
        case: vals for case, vals in grouped.items()
        if vals.get(policy_a) and vals.get(policy_b)
    }
    if not valid:
        raise ValueError("No cases contain observations for both policies.")
    case_diffs = []
    for case in sorted(valid):
        vals = valid[case]
        case_diffs.append(
            sum(vals[policy_a]) / len(vals[policy_a])
            - sum(vals[policy_b]) / len(vals[policy_b])
        )
    rng = random.Random(seed)
    boot = []
    for _ in range(bootstrap_samples):
        boot.append(sum(case_diffs[rng.randrange(len(case_diffs))]
                        for _ in range(len(case_diffs))) / len(case_diffs))
    return {
        "clusters": len(case_diffs),
        "mean_cluster_paired_difference_a_minus_b": sum(case_diffs) / len(case_diffs),
        "cluster_bootstrap_95_ci": [_quantile(boot, 0.025), _quantile(boot, 0.975)],
        "bootstrap_samples": bootstrap_samples,
        "seed": seed,
        "warning": "With few clusters, the interval is descriptive and unstable.",
    }
