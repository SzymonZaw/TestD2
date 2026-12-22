"""M16.6: controlled multi-seed scaling study for uncertain provenance CSPs.

Varies n, domain size, relation density, graph topology, and edge density.
The exact reference uses constraint-aware backtracking with explicit caps.
CSP diagnosis is compared on all pairs for small n and deterministic
distance-stratified samples for larger n. Generation, enumeration, and
diagnosis are timed separately.
"""
from __future__ import annotations

import argparse
import collections
import itertools
import json
import statistics
import time
import tracemalloc

from multiagent_ai.m16_uncertain_provenance import (
    diagnose_uncertain_pair,
    generate_uncertain_instance,
)


def enumerate_worlds_backtracking(instance, max_worlds=100_000, max_nodes=2_000_000):
    """Exact enumerator with constraint-aware variable ordering and pruning."""
    if max_worlds < 1 or max_nodes < 1:
        raise ValueError("caps must be positive")
    n, d = instance.n, instance.domain_size
    adjacency = [[] for _ in range(n)]
    for u, v, allowed_tuple in instance.edges:
        allowed = frozenset(allowed_tuple)
        adjacency[u].append((v, allowed, True))
        adjacency[v].append((u, allowed, False))

    assignment = [-1] * n
    solutions = []
    visited = 0
    exceeded = False

    def available_values(var):
        values = []
        for value in range(d):
            valid = True
            for other, allowed, forward in adjacency[var]:
                other_value = assignment[other]
                if other_value == -1:
                    continue
                pair = (value, other_value) if forward else (other_value, value)
                if pair not in allowed:
                    valid = False
                    break
            if valid:
                values.append(value)
        return values

    def search(assigned_count):
        nonlocal visited, exceeded
        if exceeded:
            return
        if visited >= max_nodes:
            exceeded = True
            return
        visited += 1
        if assigned_count == n:
            solutions.append(tuple(assignment))
            if len(solutions) > max_worlds:
                exceeded = True
            return

        candidates = []
        for var in range(n):
            if assignment[var] == -1:
                values = available_values(var)
                if not values:
                    return
                assigned_neighbors = sum(
                    assignment[other] != -1 for other, _, _ in adjacency[var]
                )
                candidates.append((len(values), -assigned_neighbors,
                                   -len(adjacency[var]), var, values))
        _, _, _, var, values = min(candidates, key=lambda x: x[:4])

        for value in values:
            assignment[var] = value
            viable = True
            for other, _, _ in adjacency[var]:
                if assignment[other] == -1 and not available_values(other):
                    viable = False
                    break
            if viable:
                search(assigned_count + 1)
            assignment[var] = -1
            if exceeded:
                return

    search(0)
    if exceeded:
        return None, visited, False
    return tuple(solutions), visited, True


def _all_pairs(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def _sample_pairs(instance, limit):
    """Deterministic distance-stratified pair sample using graph distances."""
    all_pairs = _all_pairs(instance.n)
    if limit <= 0 or len(all_pairs) <= limit:
        return all_pairs
    neighbors = [[] for _ in range(instance.n)]
    for u, v, _ in instance.edges:
        neighbors[u].append(v)
        neighbors[v].append(u)
    by_distance = collections.defaultdict(list)
    for start in range(instance.n):
        dist = {start: 0}
        queue = collections.deque([start])
        while queue:
            node = queue.popleft()
            for nxt in neighbors[node]:
                if nxt not in dist:
                    dist[nxt] = dist[node] + 1
                    queue.append(nxt)
        for end in range(start + 1, instance.n):
            by_distance[dist.get(end, instance.n + 1)].append((start, end))
    buckets = [sorted(by_distance[k]) for k in sorted(by_distance)]
    selected = []
    while len(selected) < limit and any(buckets):
        for bucket in buckets:
            if bucket and len(selected) < limit:
                selected.append(bucket.pop(0))
    return selected


def _reference_status(worlds, left, right):
    equal = any(w[left] == w[right] for w in worlds)
    different = any(w[left] != w[right] for w in worlds)
    if equal and different:
        return "AMBIGUOUS"
    if equal:
        return "COMMON_CAUSE"
    if different:
        return "DISTINCT_CAUSES"
    return "MODEL_VIOLATION"


def _measure(fn, repeats):
    elapsed, peaks, value = [], [], None
    for _ in range(repeats):
        tracemalloc.start()
        start = time.perf_counter()
        value = fn()
        elapsed.append(time.perf_counter() - start)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peaks.append(peak)
    return statistics.median(elapsed), int(statistics.median(peaks)), value


def _edge_count(n, regime, topology):
    # A cycle needs at least n edges; path/random-connected need n-1.
    minimum = n if topology == "cycle" else n - 1
    maximum = n * (n - 1) // 2
    if regime == "sparse":
        return minimum
    if regime == "dense":
        return min(maximum, max(2 * n, minimum))
    raise ValueError("regime must be sparse or dense")


def _configs(smoke=False):
    if smoke:
        return [
            (6, 3, 0.25, "path", "sparse"),
            (7, 3, 0.50, "random_connected", "dense"),
        ]
    configs = []
    for n in (8, 10, 12, 14):
        for d in (3, 4):
            for density in (0.25, 0.55):
                for topology in ("path", "cycle", "random_connected"):
                    for regime in ("sparse", "dense"):
                        configs.append((n, d, density, topology, regime))
    return configs


def run_m166(
    seeds=20, repeats=1, max_worlds=100_000,
    max_enum_nodes=2_000_000, max_csp_nodes=100_000,
    all_pairs_max_n=10, sampled_pairs=16, smoke=False, config_limit=0,
):
    if min(seeds, repeats, max_worlds, max_enum_nodes, max_csp_nodes) < 1:
        raise ValueError("seeds, repeats, and caps must be positive")
    configs = _configs(smoke)
    if config_limit:
        configs = configs[:config_limit]
    rows = []
    for config_index, (n, d, density, topology, regime) in enumerate(configs):
        edge_count = _edge_count(n, regime, topology)
        for seed_index in range(seeds):
            seed = 166000 + config_index * 100_000 + seed_index
            gen_time, gen_peak, instance = _measure(
                lambda: generate_uncertain_instance(
                    n=n, domain_size=d, topology=topology,
                    relation_density=density, seed=seed, edge_count=edge_count,
                ), repeats,
            )
            row = {
                "n": n, "domain_size": d, "relation_density": density,
                "topology": topology, "edge_regime": regime,
                "edge_count": len(instance.edges), "seed": seed,
                "generation_median_seconds": gen_time,
                "generation_peak_bytes": gen_peak, "repeats": repeats,
            }
            enum_time, enum_peak, enum_result = _measure(
                lambda: enumerate_worlds_backtracking(
                    instance, max_worlds=max_worlds, max_nodes=max_enum_nodes
                ), repeats,
            )
            worlds, enum_nodes, enum_complete = enum_result
            row.update({
                "enumeration_median_seconds": enum_time,
                "enumeration_peak_bytes": enum_peak,
                "enumeration_search_nodes": enum_nodes,
                "enumeration_complete": enum_complete,
            })
            if not enum_complete:
                row["skipped_reason"] = "exact enumeration exceeded solution or node cap"
                rows.append(row)
                continue

            pairs = _all_pairs(n) if n <= all_pairs_max_n else _sample_pairs(instance, sampled_pairs)
            reference = {pair: _reference_status(worlds, *pair) for pair in pairs}

            def run_csp():
                statuses, total_nodes, unknown = {}, 0, 0
                for pair in pairs:
                    status, _, _, used = diagnose_uncertain_pair(
                        instance, *pair, max_nodes=max_csp_nodes
                    )
                    statuses[pair] = status
                    total_nodes += used
                    unknown += status == "UNKNOWN"
                return statuses, total_nodes, unknown

            csp_time, csp_peak, csp_result = _measure(run_csp, repeats)
            csp_statuses, csp_nodes, unknown = csp_result
            mismatches = [
                [i, j, reference[(i, j)], csp_statuses[(i, j)]]
                for i, j in pairs if reference[(i, j)] != csp_statuses[(i, j)]
            ]
            row.update({
                "solution_count": len(worlds),
                "csp_pair_mode": "all_pairs" if len(pairs) == n * (n - 1) // 2 else "distance_stratified_sample",
                "pairs_checked": len(pairs),
                "all_pairs": n * (n - 1) // 2,
                "pair_coverage": len(pairs) / (n * (n - 1) // 2),
                "csp_median_seconds": csp_time,
                "csp_peak_bytes": csp_peak,
                "csp_total_solver_nodes": csp_nodes,
                "csp_unknown_pairs": unknown,
                "status_match_rate": 1.0 - len(mismatches) / len(pairs),
                "mismatch_count": len(mismatches),
                "mismatch_examples": mismatches[:5],
                "time_ratio_enumeration_over_csp": enum_time / csp_time if csp_time else None,
                "peak_memory_ratio_enumeration_over_csp": enum_peak / csp_peak if csp_peak else None,
            })
            rows.append(row)

    completed = [r for r in rows if "skipped_reason" not in r]
    groups = collections.defaultdict(list)
    for row in completed:
        key = (row["n"], row["domain_size"], row["relation_density"],
               row["topology"], row["edge_regime"])
        groups[key].append(row)
    aggregates = {}
    for key, group in groups.items():
        aggregates["|".join(map(str, key))] = {
            "instances": len(group),
            "mean_solutions": statistics.mean(r["solution_count"] for r in group),
            "median_enumeration_seconds": statistics.median(r["enumeration_median_seconds"] for r in group),
            "median_csp_seconds": statistics.median(r["csp_median_seconds"] for r in group),
            "median_time_ratio_enum_over_csp": statistics.median(r["time_ratio_enumeration_over_csp"] for r in group),
            "median_enumeration_nodes": statistics.median(r["enumeration_search_nodes"] for r in group),
            "median_csp_nodes": statistics.median(r["csp_total_solver_nodes"] for r in group),
            "mean_pair_coverage": statistics.mean(r["pair_coverage"] for r in group),
            "all_statuses_match": all(r["mismatch_count"] == 0 for r in group),
            "all_csp_complete": all(r["csp_unknown_pairs"] == 0 for r in group),
        }
    return {
        "protocol": "m16.6_controlled_multiseed_scaling",
        "seeds_per_configuration": seeds, "repeats": repeats,
        "configuration_count": len(configs),
        "planned_instances": len(configs) * seeds,
        "completed_instances": len(completed),
        "skipped_instances": len(rows) - len(completed),
        "max_worlds": max_worlds, "max_enumeration_search_nodes": max_enum_nodes,
        "max_csp_nodes_per_query": max_csp_nodes,
        "all_pairs_max_n": all_pairs_max_n, "sampled_pairs_for_larger_n": sampled_pairs,
        "all_statuses_match": all(r["mismatch_count"] == 0 for r in completed),
        "all_csp_complete": all(r["csp_unknown_pairs"] == 0 for r in completed),
        "aggregates": aggregates, "cases": rows,
        "interpretation_warnings": [
            "The default factorial design has 96 configurations and 20 seeds per configuration (1920 planned instances).",
            "All pairs are checked for n <= all_pairs_max_n; larger instances use deterministic distance-stratified samples.",
            "Capped exact enumeration is skipped; partial worlds are never treated as exact.",
            "Generation, exact enumeration, and CSP diagnosis are measured separately.",
            "The CSP solver is the custom AC-3/MRV implementation from M16.5, not a universal solver baseline.",
            "Topology and edge regime are controlled, but treewidth is not independently fixed.",
            "tracemalloc measures Python-traced allocations, not process RSS.",
            "Synthetic results do not establish performance on real LLM/RAG provenance traces.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-worlds", type=int, default=100_000)
    parser.add_argument("--max-enum-nodes", type=int, default=2_000_000)
    parser.add_argument("--max-csp-nodes", type=int, default=100_000)
    parser.add_argument("--all-pairs-max-n", type=int, default=10)
    parser.add_argument("--sampled-pairs", type=int, default=16)
    parser.add_argument("--config-limit", type=int, default=0)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_m166(
        seeds=args.seeds, repeats=args.repeats, max_worlds=args.max_worlds,
        max_enum_nodes=args.max_enum_nodes, max_csp_nodes=args.max_csp_nodes,
        all_pairs_max_n=args.all_pairs_max_n, sampled_pairs=args.sampled_pairs,
        smoke=args.smoke, config_limit=args.config_limit,
    ), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
