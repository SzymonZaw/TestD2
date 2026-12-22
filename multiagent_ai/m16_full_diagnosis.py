"""M16.4: full all-pairs diagnosis benchmark with cached exact reference worlds."""
from __future__ import annotations

import argparse
import gc
import json
import statistics
import time
import tracemalloc

from multiagent_ai.m16_provenance_identifiability import (
    TOPOLOGIES,
    diagnose_pair_csp,
    enumerate_worlds,
    generate_instance,
    instance_summary,
)


def _reference_status(worlds, left, right):
    has_equal = any(world[left] == world[right] for world in worlds)
    has_different = any(world[left] != world[right] for world in worlds)
    if has_equal and has_different:
        return "AMBIGUOUS"
    if has_equal:
        return "COMMON_CAUSE"
    if has_different:
        return "DISTINCT_CAUSES"
    return "MODEL_VIOLATION"


def _measure(fn, repeats):
    durations, peaks = [], []
    result = None
    fn()  # warm-up outside measurement
    for _ in range(repeats):
        gc.collect()
        tracemalloc.start()
        started = time.perf_counter()
        result = fn()
        durations.append(time.perf_counter() - started)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peaks.append(peak)
    return statistics.median(durations), int(statistics.median(peaks)), result


def _all_pairs_reference(instance, max_worlds):
    worlds = enumerate_worlds(instance, max_worlds=max_worlds)
    statuses = {}
    for left in range(instance.n):
        for right in range(left + 1, instance.n):
            statuses[(left, right)] = _reference_status(worlds, left, right)
    return len(worlds), statuses


def _all_pairs_csp(instance, max_nodes):
    statuses = {}
    nodes = 0
    unknown = 0
    for left in range(instance.n):
        for right in range(left + 1, instance.n):
            result = diagnose_pair_csp(instance, left, right, max_nodes=max_nodes)
            statuses[(left, right)] = result.status
            nodes += result.solver_nodes
            unknown += result.status == "UNKNOWN"
    return statuses, nodes, unknown


def run_full_diagnosis(repeats=3, seeds=20, max_worlds=10000,
                       max_nodes=100000, smoke=False):
    """Compare complete all-pairs diagnosis on identical instances.

    The exact worlds are enumerated once per reference run, not once per pair.
    The CSP still solves equality and disequality independently for each pair.
    """
    if repeats < 1 or seeds < 1:
        raise ValueError("repeats and seeds must be positive")
    configs = (
        [(8, 3, 2, "path", 10), (8, 3, 2, "random_connected", 10)]
        if smoke else
        [
            (8, 2, 2, "path", 8),
            (16, 3, 4, "path", 20),
            (32, 3, 4, "random_connected", 48),
            (64, 3, 8, "random_connected", 112),
        ]
    )
    cases = []
    for config_index, (n, d, c, topology, edge_count) in enumerate(configs):
        for seed_index in range(seeds):
            seed = 164000 + config_index * 1000 + seed_index
            instance = generate_instance(
                n=n, domain_size=d, component_count=c,
                topology=topology, seed=seed, edge_count=edge_count,
            )
            row = {
                **instance_summary(instance),
                "seed_family": seed_index,
                "pair_count": n * (n - 1) // 2,
                "repeats": repeats,
            }
            if instance.expected_solution_count > max_worlds:
                row["skipped_reason"] = (
                    f"{instance.expected_solution_count} worlds exceeds "
                    f"max_worlds={max_worlds}"
                )
                cases.append(row)
                continue

            enum_time, enum_peak, enum_result = _measure(
                lambda: _all_pairs_reference(instance, max_worlds), repeats
            )
            csp_time, csp_peak, csp_result = _measure(
                lambda: _all_pairs_csp(instance, max_nodes), repeats
            )
            world_count, reference = enum_result
            symbolic, total_nodes, unknown = csp_result
            mismatches = [
                [left, right, reference[(left, right)], symbolic[(left, right)]]
                for left, right in reference
                if reference[(left, right)] != symbolic[(left, right)]
            ]
            row.update({
                "enumerated_worlds": world_count,
                "enumeration_all_pairs_median_seconds": enum_time,
                "csp_all_pairs_median_seconds": csp_time,
                "enumeration_peak_bytes": enum_peak,
                "csp_peak_bytes": csp_peak,
                "csp_total_solver_nodes": total_nodes,
                "csp_unknown_pairs": unknown,
                "status_match_rate": (
                    1.0 - len(mismatches) / len(reference) if reference else 1.0
                ),
                "mismatch_count": len(mismatches),
                "mismatch_examples": mismatches[:10],
                "time_ratio_enumeration_over_csp": (
                    enum_time / csp_time if csp_time else None
                ),
                "peak_memory_ratio_enumeration_over_csp": (
                    enum_peak / csp_peak if csp_peak else None
                ),
            })
            cases.append(row)
    completed = [row for row in cases if "skipped_reason" not in row]
    return {
        "protocol": "m16.4_full_all_pairs_diagnosis",
        "repeats": repeats,
        "seeds_per_configuration": seeds,
        "max_worlds": max_worlds,
        "max_nodes_per_csp_query": max_nodes,
        "completed_instances": len(completed),
        "skipped_instances": len(cases) - len(completed),
        "total_pairs": sum(row["pair_count"] for row in completed),
        "all_statuses_match": all(row["mismatch_count"] == 0 for row in completed),
        "all_csp_complete": all(row["csp_unknown_pairs"] == 0 for row in completed),
        "cases": cases,
        "interpretation_warnings": [
            "The exact reference materializes worlds once per instance, then classifies every pair.",
            "CSP performs two bounded queries per pair; max_nodes applies separately to each query.",
            "tracemalloc measures Python-traced allocations, not process RSS.",
            "The generated modular-difference constraints are highly structured; this is not a general CSP hardness benchmark.",
            "Extra graph edges are redundant consequences of the planted assignment and may improve propagation rather than make inference harder.",
            "Results are descriptive for these synthetic instances and this machine only.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--max-worlds", type=int, default=10000)
    parser.add_argument("--max-nodes", type=int, default=100000)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_full_diagnosis(
        repeats=args.repeats, seeds=args.seeds,
        max_worlds=args.max_worlds, max_nodes=args.max_nodes,
        smoke=args.smoke,
    ), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
