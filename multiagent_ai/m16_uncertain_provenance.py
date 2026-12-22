"""M16.5: diagnosis with uncertain binary provenance relations.

Unlike M16.1-M16.4, an edge permits a set of value pairs rather than
encoding one exact modular difference. The exact reference enumerates all
solutions once; the CSP checks equality and disequality for each node pair.
"""
from __future__ import annotations

import argparse
import gc
import itertools
import json
import random
import statistics
import time
import tracemalloc
from dataclasses import dataclass


@dataclass(frozen=True)
class UncertainRelationInstance:
    n: int
    domain_size: int
    topology: str
    relation_density: float
    seed: int
    edges: tuple[tuple[int, int, tuple[tuple[int, int], ...]], ...]
    planted: tuple[int, ...]

    @property
    def expected_relation_count(self):
        return sum(len(allowed) for _, _, allowed in self.edges)


def _graph_edges(n, topology, seed, edge_count=None):
    if n < 3:
        raise ValueError("n must be >= 3")
    rng = random.Random(seed)
    edges = set()

    def add(a, b):
        if a != b:
            edges.add((min(a, b), max(a, b)))

    if topology == "path":
        for i in range(n - 1):
            add(i, i + 1)
    elif topology == "cycle":
        for i in range(n):
            add(i, (i + 1) % n)
    elif topology == "random_connected":
        for i in range(1, n):
            add(i, rng.randrange(i))
    else:
        raise ValueError("topology must be path, cycle, or random_connected")

    maximum = n * (n - 1) // 2
    target = len(edges) if edge_count is None else edge_count
    if target < len(edges) or target > maximum:
        raise ValueError(f"edge_count must be in [{len(edges)}, {maximum}]")
    candidates = [
        (i, j) for i in range(n) for j in range(i + 1, n)
        if (i, j) not in edges
    ]
    rng.shuffle(candidates)
    edges.update(candidates[:target - len(edges)])
    return tuple(sorted(edges))


def generate_uncertain_instance(
    n=8, domain_size=3, topology="path", relation_density=0.35,
    seed=0, edge_count=None,
):
    if domain_size < 2:
        raise ValueError("domain_size must be >= 2")
    if not 0.0 < relation_density <= 1.0:
        raise ValueError("relation_density must be in (0, 1]")
    rng = random.Random(seed ^ 0x1652026)
    planted = tuple(rng.randrange(domain_size) for _ in range(n))
    pairs = tuple(itertools.product(range(domain_size), repeat=2))
    target = max(1, min(len(pairs), round(len(pairs) * relation_density)))
    relations = []
    for u, v in _graph_edges(n, topology, seed, edge_count):
        required = (planted[u], planted[v])
        allowed = {required}
        candidates = [p for p in pairs if p != required]
        rng.shuffle(candidates)
        allowed.update(candidates[:target - 1])
        relations.append((u, v, tuple(sorted(allowed))))
    return UncertainRelationInstance(
        n, domain_size, topology, relation_density, seed,
        tuple(relations), planted,
    )


def _relation_map(instance, extra=None):
    constraints = [(u, v, frozenset(allowed)) for u, v, allowed in instance.edges]
    if extra is not None:
        left, right, same = extra
        allowed = (
            {(x, y) for x in range(instance.domain_size)
             for y in range(instance.domain_size) if x == y}
            if same else
            {(x, y) for x in range(instance.domain_size)
             for y in range(instance.domain_size) if x != y}
        )
        constraints.append((left, right, frozenset(allowed)))
    return constraints


def _ac3(domains, constraints):
    neighbors = {i: [] for i in range(len(domains))}
    queue = []
    for u, v, allowed in constraints:
        neighbors[u].append((v, allowed, True))
        neighbors[v].append((u, allowed, False))
        queue.extend(((u, v, allowed, True), (v, u, allowed, False)))
    cursor = 0
    while cursor < len(queue):
        xi, xj, allowed, forward = queue[cursor]
        cursor += 1
        revised = False
        kept = []
        for a in domains[xi]:
            supported = any(
                ((a, b) if forward else (b, a)) in allowed
                for b in domains[xj]
            )
            if supported:
                kept.append(a)
            else:
                revised = True
        if revised:
            domains[xi] = tuple(kept)
            if not kept:
                return False
            for xk, other_allowed, other_forward in neighbors[xi]:
                if xk != xj:
                    queue.append((xk, xi, other_allowed, not other_forward))
    return True


def solve_uncertain_csp(instance, left, right, same, max_nodes=100_000):
    if left == right or not (0 <= left < instance.n and 0 <= right < instance.n):
        raise ValueError("pair must contain two distinct valid indices")
    if max_nodes < 1:
        raise ValueError("max_nodes must be positive")
    constraints = _relation_map(instance, (left, right, same))
    degree = [0] * instance.n
    for u, v, _ in constraints:
        degree[u] += 1
        degree[v] += 1
    nodes = 0
    exhausted = False

    def search(state):
        nonlocal nodes, exhausted
        if nodes >= max_nodes:
            exhausted = True
            return None
        nodes += 1
        current = list(state)
        if not _ac3(current, constraints):
            return None
        if all(len(x) == 1 for x in current):
            return tuple(x[0] for x in current)
        variable = min(
            (i for i, values in enumerate(current) if len(values) > 1),
            key=lambda i: (len(current[i]), -degree[i], i),
        )
        for value in current[variable]:
            child = list(current)
            child[variable] = (value,)
            witness = search(child)
            if witness is not None:
                return witness
            if exhausted:
                return None
        return None

    witness = search([tuple(range(instance.domain_size)) for _ in range(instance.n)])
    if witness is not None:
        return "SAT", witness, nodes
    return ("UNKNOWN" if exhausted else "UNSAT"), None, nodes


def diagnose_uncertain_pair(instance, left, right, max_nodes=100_000):
    eq, eq_witness, eq_nodes = solve_uncertain_csp(
        instance, left, right, True, max_nodes
    )
    ne, ne_witness, ne_nodes = solve_uncertain_csp(
        instance, left, right, False, max_nodes
    )
    if eq == "SAT" and ne == "SAT":
        status = "AMBIGUOUS"
    elif eq == "SAT" and ne == "UNSAT":
        status = "COMMON_CAUSE"
    elif eq == "UNSAT" and ne == "SAT":
        status = "DISTINCT_CAUSES"
    elif eq == "UNSAT" and ne == "UNSAT":
        status = "MODEL_VIOLATION"
    else:
        status = "UNKNOWN"
    return status, eq_witness, ne_witness, eq_nodes + ne_nodes


def enumerate_uncertain_worlds(instance, max_worlds=100_000):
    """Brute-force exact reference; return None if the cap is exceeded."""
    worlds = []
    domains = range(instance.domain_size)
    constraints = _relation_map(instance)
    for assignment in itertools.product(domains, repeat=instance.n):
        if all((assignment[u], assignment[v]) in allowed
               for u, v, allowed in constraints):
            worlds.append(assignment)
            if len(worlds) > max_worlds:
                return None
    return tuple(worlds)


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
    times, peaks, result = [], [], None
    for _ in range(repeats):
        gc.collect()
        tracemalloc.start()
        start = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - start)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peaks.append(peak)
    return statistics.median(times), int(statistics.median(peaks)), result


def _pairs(instance):
    return [(i, j) for i in range(instance.n) for j in range(i + 1, instance.n)]


def run_m165(repeats=1, seeds=1, max_worlds=20_000, max_nodes=100_000, smoke=False):
    if repeats < 1 or seeds < 1:
        raise ValueError("repeats and seeds must be positive")
    configs = (
        [(6, 3, "path", 0.35, 5), (6, 3, "random_connected", 0.55, 7)]
        if smoke else
        [
            (8, 3, "path", 0.25, 7),
            (8, 3, "random_connected", 0.45, 10),
            (10, 3, "random_connected", 0.30, 14),
            (10, 4, "random_connected", 0.45, 14),
        ]
    )
    cases = []
    for ci, (n, d, topology, density, edge_count) in enumerate(configs):
        for si in range(seeds):
            seed = 165000 + ci * 1000 + si
            instance = generate_uncertain_instance(
                n, d, topology, density, seed, edge_count
            )
            pairs = _pairs(instance)
            row = {
                "n": n, "domain_size": d, "topology": topology,
                "relation_density": density, "seed": seed,
                "edge_count": len(instance.edges), "pair_count": len(pairs),
                "allowed_relation_tuples": instance.expected_relation_count,
                "repeats": repeats,
            }
            worlds = enumerate_uncertain_worlds(instance, max_worlds)
            if worlds is None:
                row["skipped_reason"] = f"solution count exceeds max_worlds={max_worlds}"
                cases.append(row)
                continue

            def reference():
                # Include full enumeration in the measured reference cost.
                measured_worlds = enumerate_uncertain_worlds(instance, max_worlds)
                if measured_worlds is None:
                    raise RuntimeError("preflight and timed enumeration disagree")
                return {
                    pair: _reference_status(measured_worlds, *pair)
                    for pair in pairs
                }

            def symbolic():
                out, nodes, unknown = {}, 0, 0
                for pair in pairs:
                    status, _, _, used = diagnose_uncertain_pair(
                        instance, *pair, max_nodes=max_nodes
                    )
                    out[pair] = status
                    nodes += used
                    unknown += status == "UNKNOWN"
                return out, nodes, unknown

            enum_time, enum_peak, reference_statuses = _measure(reference, repeats)
            csp_time, csp_peak, (csp_statuses, nodes, unknown) = _measure(symbolic, repeats)
            mismatches = [
                [i, j, reference_statuses[(i, j)], csp_statuses[(i, j)]]
                for i, j in pairs if reference_statuses[(i, j)] != csp_statuses[(i, j)]
            ]
            row.update({
                "solution_count": len(worlds),
                "enumeration_all_pairs_median_seconds": enum_time,
                "csp_all_pairs_median_seconds": csp_time,
                "enumeration_peak_bytes": enum_peak,
                "csp_peak_bytes": csp_peak,
                "csp_total_solver_nodes": nodes,
                "csp_unknown_pairs": unknown,
                "status_match_rate": 1.0 - len(mismatches) / len(pairs),
                "mismatch_count": len(mismatches),
                "mismatch_examples": mismatches[:10],
                "time_ratio_enumeration_over_csp": enum_time / csp_time if csp_time else None,
                "peak_memory_ratio_enumeration_over_csp": enum_peak / csp_peak if csp_peak else None,
            })
            cases.append(row)
    completed = [x for x in cases if "skipped_reason" not in x]
    return {
        "protocol": "m16.5_uncertain_binary_provenance_relations",
        "repeats": repeats, "seeds_per_configuration": seeds,
        "max_worlds": max_worlds, "max_nodes_per_csp_query": max_nodes,
        "completed_instances": len(completed),
        "skipped_instances": len(cases) - len(completed),
        "total_pairs": sum(x["pair_count"] for x in completed),
        "all_statuses_match": all(x["mismatch_count"] == 0 for x in completed),
        "all_csp_complete": all(x["csp_unknown_pairs"] == 0 for x in completed),
        "cases": cases,
        "interpretation_warnings": [
            "Each edge is an allowed-pair relation, not an exact modular-difference equation.",
            "Relation density controls local ambiguity but does not directly determine global solution count.",
            "The exact reference brute-forces assignments and is capped by max_worlds.",
            "CSP uses binary arc consistency plus MRV/degree backtracking; this is not a universal solver comparison.",
            "Graph topology and relation density are varied, but treewidth is not independently controlled.",
            "Synthetic results do not establish performance on real provenance traces.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--seeds", type=int, default=1)
    parser.add_argument("--max-worlds", type=int, default=20_000)
    parser.add_argument("--max-nodes", type=int, default=100_000)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_m165(
        repeats=args.repeats, seeds=args.seeds, max_worlds=args.max_worlds,
        max_nodes=args.max_nodes, smoke=args.smoke,
    ), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
