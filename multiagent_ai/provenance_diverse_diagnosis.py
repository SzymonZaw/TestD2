"""Synthetic comparison of provenance-diverse active diagnosis policies.

The generator exposes source-root groups and latent common causes. It is not
a live RAG/LLM evaluation and its risk bounds depend on stated assumptions.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
from collections import defaultdict
from typing import Any

POLICIES = ("minimax", "nominal_two_channel", "correlation_aware",
            "provenance_diverse", "oracle")
FAULTS = ("retrieval", "stale_source", "truncation", "handoff",
          "tool_schema", "aggregation", "prompt_injection")


def make_episode(rng: random.Random, *, global_shock_rate: float,
                 group_shock_rate: float, validator_shock_rate: float,
                 validation_flip_rate: float = 0.001,
                 channel_noise: float = 0.002) -> dict[str, Any]:
    worlds = [frozenset(c) for n in (1, 2, 3)
              for c in itertools.combinations(FAULTS, n)]
    rng.shuffle(worlds)
    n = rng.randint(6, 9)
    worlds = worlds[:n]
    actual = rng.randrange(n)
    candidates = {actual}
    for i in range(n):
        if i != actual and rng.random() < 0.78:
            candidates.add(i)
    global_shock = rng.random() < global_shock_rate
    group_shocks = tuple(rng.random() < group_shock_rate for _ in range(8))
    validator_shock = rng.random() < validator_shock_rate
    probes = []
    for j in range(14):
        labels = ("a", "b", "c")
        outcomes = tuple(rng.choice(labels) for _ in range(n))
        safe_count = max(1, round(n * rng.uniform(0.68, 0.94)))
        true_safe = frozenset(rng.sample(range(n), safe_count))
        declared = set(true_safe)
        validated = set(true_safe)
        for i in range(n):
            if rng.random() < 0.05:
                (declared.remove(i) if i in declared else declared.add(i))
            if rng.random() < validation_flip_rate:
                (validated.remove(i) if i in validated else validated.add(i))
        if validator_shock:
            validated = set(range(n))
        groups = tuple(rng.randrange(8) for _ in range(3))
        observed = []
        expected = outcomes[actual]
        for group in groups:
            value = expected
            if global_shock or group_shocks[group]:
                value = labels[(labels.index(value) + 1) % len(labels)]
            if rng.random() < channel_noise:
                value = rng.choice([x for x in labels if x != value])
            observed.append(value)
        probes.append({
            "name": f"probe_{j}", "outcomes": outcomes,
            "true_safe": true_safe, "declared_safe": frozenset(declared),
            "validated_safe": frozenset(validated), "groups": groups,
            "observed": tuple(observed), "cost_per_channel": 0.5,
        })
    return {
        "worlds": tuple(worlds), "actual": actual,
        "initial": frozenset(candidates), "probes": tuple(probes),
        "global_shock": global_shock, "group_shocks": group_shocks,
        "validator_shock": validator_shock,
    }


def _worst_partition(probe: dict[str, Any], candidates: frozenset[int]) -> int:
    parts: dict[str, int] = defaultdict(int)
    for i in candidates:
        parts[probe["outcomes"][i]] += 1
    return max(parts.values(), default=0)


def _choose(probes: tuple[dict[str, Any], ...], candidates: frozenset[int],
            used: frozenset[str], used_groups: frozenset[int], policy: str,
            *, spent: float, budget: float, risk_budget: float,
            bounds: dict[str, float]) -> dict[str, Any] | None:
    options = []
    for p in probes:
        if p["name"] in used:
            continue
        channels = 1 if policy == "minimax" else (3 if policy == "oracle" else 2)
        cost = channels * p["cost_per_channel"]
        if spent + cost > budget + 1e-12:
            continue
        if policy == "minimax":
            if not candidates.issubset(p["declared_safe"]):
                continue
        elif policy == "oracle":
            if not candidates.issubset(p["true_safe"]):
                continue
        else:
            if not candidates.issubset(p["validated_safe"]):
                continue
        if len({p["outcomes"][i] for i in candidates}) <= 1:
            continue
        if policy == "provenance_diverse":
            groups = p["groups"]
            if len(set(groups[:2])) != 2 or set(groups[:2]) & set(used_groups):
                continue
            validator_bound = bounds["validator"] + len(candidates) * (len(used) + 1) * bounds["validation_flip"]
            error_bound = (bounds["global"] + (len(used) + 1)
                           * (bounds["group"] + bounds["channel_noise"]) ** 2)
            if validator_bound + error_bound > risk_budget:
                continue
        elif policy == "correlation_aware":
            g0, g1 = p["groups"][:2]
            group_joint = (bounds["group"] + 2 * bounds["channel_noise"]
                           if g0 == g1 else (bounds["group"] + bounds["channel_noise"]) ** 2)
            validator_bound = bounds["validator"] + len(candidates) * (len(used) + 1) * bounds["validation_flip"]
            error_bound = bounds["global"] + (len(used) + 1) * group_joint
            if validator_bound + error_bound > risk_budget:
                continue
        elif policy == "nominal_two_channel":
            if len(candidates) * bounds["validation_flip"] > risk_budget:
                continue
        options.append(p)
    if not options:
        return None
    return min(options, key=lambda p: (_worst_partition(p, candidates),
                                      p["cost_per_channel"], p["name"]))


def run_episode(ep: dict[str, Any], policy: str, *, budget: float = 12.0,
                risk_budget: float = 0.05,
                bounds: dict[str, float] | None = None) -> dict[str, Any]:
    bounds = bounds or {"global": 0.01, "group": 0.10, "validator": 0.01,
                        "validation_flip": 0.001, "channel_noise": 0.002}
    candidates = frozenset(ep["initial"])
    used: frozenset[str] = frozenset()
    used_groups: frozenset[int] = frozenset()
    spent = 0.0
    queries = 0
    unknown = False
    risk_bound_max = 0.0
    while len({ep["worlds"][i] for i in candidates}) > 1:
        p = _choose(ep["probes"], candidates, used, used_groups, policy,
                    spent=spent, budget=budget, risk_budget=risk_budget,
                    bounds=bounds)
        if p is None:
            break
        if policy == "oracle":
            # Privileged comparator: knows actual world and realized latent
            # shocks, and chooses only probes whose three channels are clean.
            if ep["actual"] not in p["true_safe"]:
                used = used | {p["name"]}
                continue
            expected = p["outcomes"][ep["actual"]]
            channels_clean = (
                all((not ep["global_shock"]) and (not ep["group_shocks"][g])
                    for g in p["groups"])
                and p["observed"] == (expected, expected, expected)
            )
            if not channels_clean:
                used = used | {p["name"]}
                continue
            observations = (expected, expected, expected)
        elif policy == "minimax":
            observations = p["observed"][:2][:1]
        elif policy in ("nominal_two_channel", "correlation_aware"):
            observations = p["observed"][:2]
            if policy == "correlation_aware":
                g0, g1 = p["groups"][:2]
                joint = (
                    bounds["group"] + 2 * bounds["channel_noise"]
                    if g0 == g1 else (bounds["group"] + bounds["channel_noise"]) ** 2)
                risk_bound_max = max(risk_bound_max, bounds["global"]
                                     + (len(used) + 1) * joint + bounds["validator"]
                                     + len(candidates) * (len(used) + 1) * bounds["validation_flip"])
        else:
            observations = p["observed"][:2]
            risk_bound_max = max(risk_bound_max,
                bounds["global"] + (len(used) + 1)
                * (bounds["group"] + bounds["channel_noise"]) ** 2
                + bounds["validator"]
                + len(candidates) * (len(used) + 1) * bounds["validation_flip"])
        spent += len(observations) * p["cost_per_channel"]
        queries += 1
        used = used | {p["name"]}
        used_groups = used_groups | frozenset(p["groups"][:len(observations)])
        if len(set(observations)) != 1:
            # Contradictory channels do not eliminate worlds. Keep the current
            # hypothesis set and seek a fresh probe from unused provenance roots.
            continue
        value = observations[0]
        next_candidates = frozenset(i for i in candidates if p["outcomes"][i] == value)
        if not next_candidates:
            unknown = True
            break
        candidates = next_candidates
    hypotheses = {ep["worlds"][i] for i in candidates}
    identified = len(hypotheses) == 1 and not unknown
    predicted = next(iter(hypotheses)) if identified else None
    actual = ep["worlds"][ep["actual"]]
    return {
        "identified": identified, "correct": bool(identified and predicted == actual),
        "false_identification": bool(identified and predicted != actual),
        "unknown": unknown, "unsafe_probe": any(
            ep["actual"] not in p["true_safe"] for p in ep["probes"]
            if p["name"] in used),
        "queries": queries, "query_cost": spent,
        "remaining_hypotheses": len(hypotheses),
        "risk_bound": risk_bound_max, "validator_shock": ep["validator_shock"],
        "global_shock": ep["global_shock"],
    }


def _wilson(k: int, n: int) -> list[float]:
    if not n:
        return [0.0, 1.0]
    z = 1.959963984540054
    p = k / n
    d = 1 + z*z/n
    center = (p + z*z/(2*n))/d
    half = z*((p*(1-p)/n + z*z/(4*n*n))**0.5)/d
    return [max(0.0, center-half), min(1.0, center+half)]


def _summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    def rate(k: int) -> dict[str, Any]:
        return {"estimate": k/n, "wilson_95": _wilson(k, n)}
    identified = sum(x["identified"] for x in rows)
    return {
        "episodes": n, "correct_identification": rate(sum(x["correct"] for x in rows)),
        "coverage": rate(identified),
        "false_identification": rate(sum(x["false_identification"] for x in rows)),
        "false_identification_given_identification": (
            sum(x["false_identification"] for x in rows)/identified if identified else None),
        "unsafe_probe_episode_rate": rate(sum(x["unsafe_probe"] for x in rows)),
        "unknown_rate": rate(sum(x["unknown"] for x in rows)),
        "mean_query_cost": sum(x["query_cost"] for x in rows)/n,
        "mean_queries": sum(x["queries"] for x in rows)/n,
        "mean_remaining_hypotheses": sum(x["remaining_hypotheses"] for x in rows)/n,
        "maximum_risk_bound": max(x["risk_bound"] for x in rows),
        "episodes_over_risk_budget": sum(x["risk_bound"] > 0.05 for x in rows),
    }


def _matched_cost_strata(records: dict[str, list[dict[str, Any]]]) -> dict[str, list[dict[str, Any]]]:
    bands = ((0.0, 0.0, "zero"), (0.0, 1.0, "(0,1]"),
             (1.0, 2.0, "(1,2]"), (2.0, 4.0, "(2,4]"),
             (4.0, 8.0, "(4,8]"), (8.0, 12.0, "(8,12]"))
    output = {}
    for policy, rows in records.items():
        output[policy] = []
        for lo, hi, label in bands:
            subset = [x for x in rows if
                      (x["query_cost"] == 0.0 if label == "zero"
                       else lo < x["query_cost"] <= hi)]
            n = len(subset)
            output[policy].append({
                "realized_cost_band": label, "episodes": n,
                "correct_identification_rate": (
                    sum(x["correct"] for x in subset)/n if n else None),
                "false_identification_rate": (
                    sum(x["false_identification"] for x in subset)/n if n else None),
                "unsafe_probe_episode_rate": (
                    sum(x["unsafe_probe"] for x in subset)/n if n else None),
            })
    return output


def run_sweep(*, episodes_per_seed: int = 100, seed_count: int = 5,
              seed_start: int = 901, global_rates: tuple[float, ...] = (0, .01, .03, .05),
              group_rates: tuple[float, ...] = (.05, .15),
              risk_budget: float = .05) -> dict[str, Any]:
    if episodes_per_seed < 1 or seed_count < 2:
        raise ValueError("episodes_per_seed >= 1 and seed_count >= 2 required")
    cells = []
    for gi, global_rate in enumerate(global_rates):
        for ri, group_rate in enumerate(group_rates):
            records = {p: [] for p in POLICIES}
            for seed in range(seed_start, seed_start + seed_count):
                rng = random.Random(seed * 1009 + gi * 71 + ri * 997)
                policy_rng = {p: random.Random(seed * 900001 + i * 113)
                              for i, p in enumerate(POLICIES)}
                for _ in range(episodes_per_seed):
                    ep = make_episode(rng, global_shock_rate=global_rate,
                                      group_shock_rate=group_rate,
                                      validator_shock_rate=.01)
                    for policy in POLICIES:
                        records[policy].append(run_episode(ep, policy,
                            risk_budget=risk_budget,
                            bounds={"global": global_rate, "group": group_rate,
                                    "validator": .01, "validation_flip": .001,
                                    "channel_noise": .002}))
            summaries = {p: _summary(rows) for p, rows in records.items()}
            cells.append({
                "global_common_cause_rate": global_rate,
                "within_root_common_shock_rate": group_rate,
                "episodes": episodes_per_seed * seed_count,
                "policies": summaries,
                "matched_realized_cost_strata": _matched_cost_strata(records),
                "provenance_diverse_minus_nominal_correct_rate":
                    summaries["provenance_diverse"]["correct_identification"]["estimate"]
                    - summaries["nominal_two_channel"]["correct_identification"]["estimate"],
                "provenance_diverse_minus_correlation_aware_correct_rate":
                    summaries["provenance_diverse"]["correct_identification"]["estimate"]
                    - summaries["correlation_aware"]["correct_identification"]["estimate"],
            })
    return {
        "protocol": "provenance_diverse_active_diagnosis_sweep_v1",
        "synthetic_only": True, "episodes_per_seed": episodes_per_seed,
        "seed_count": seed_count, "total_episodes_per_cell": episodes_per_seed*seed_count,
        "global_common_cause_rates": list(global_rates),
        "within_root_common_shock_rates": list(group_rates),
        "risk_budget": risk_budget, "cells": cells,
        "limits": [
            "The provenance-diverse policy uses three pairwise distinct source-root groups and does not reuse groups across probes.",
            "Within-root shocks are independent across root groups; a global shock can still corrupt every group.",
            "The correlation-aware and provenance-diverse policies are given generator upper bounds; deployment estimates are not learned here.",
            "The oracle knows the actual world and realized latent shocks and is a privileged upper bound.",
            "A query is counted per evidence channel at 0.5 cost units; all policies share the same episode worlds and latent shocks.",
            "No LLM, RAG retriever, external tool, or recovery action is executed."
        ]
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes-per-seed", type=int, default=100)
    parser.add_argument("--seed-count", type=int, default=5)
    parser.add_argument("--seed-start", type=int, default=901)
    args = parser.parse_args()
    print(json.dumps(run_sweep(episodes_per_seed=args.episodes_per_seed,
                              seed_count=args.seed_count,
                              seed_start=args.seed_start), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
