"""M7: controlled graph-structure experiment for finite diagnosis complexity.

M7 holds variable count and factor count fixed while changing graph topology,
factor tightness and fault-variable density. It compares exact enumeration
with the same generic finite-CSP DFS diagnosis routine. A min-fill heuristic
estimates primal-graph treewidth; this is a structural descriptor, not a proof
of solver complexity.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import statistics
import time
import tracemalloc
from pathlib import Path
from typing import Any

from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP


def make_graph(n: int, topology: str, seed: int) -> tuple[tuple[int, int], ...]:
    if n < 4:
        raise ValueError("n must be at least 4")
    m = 2 * n - 3
    if topology == "bandwidth2":
        edges = {(i, i + 1) for i in range(n - 1)}
        edges.update((i, i + 2) for i in range(n - 2))
        return tuple(sorted(edges))
    if topology == "random_fixed_m":
        rng = random.Random(seed)
        all_edges = list(itertools.combinations(range(n), 2))
        return tuple(sorted(rng.sample(all_edges, m)))
    raise ValueError(f"unknown topology: {topology}")


def min_fill_width(n: int, edges: tuple[tuple[int, int], ...]) -> int:
    """Return min-fill heuristic induced width of the primal graph."""
    adjacency = {i: set() for i in range(n)}
    for left, right in edges:
        adjacency[left].add(right)
        adjacency[right].add(left)
    width = 0
    while adjacency:
        def score(node: int) -> tuple[int, int, int]:
            neighbors = adjacency[node]
            missing = sum(
                1 for a, b in itertools.combinations(neighbors, 2)
                if b not in adjacency[a]
            )
            return missing, len(neighbors), node

        node = min(adjacency, key=score)
        neighbors = list(adjacency[node])
        width = max(width, len(neighbors))
        for a, b in itertools.combinations(neighbors, 2):
            adjacency[a].add(b)
            adjacency[b].add(a)
        for neighbor in neighbors:
            adjacency[neighbor].discard(node)
        del adjacency[node]
    return width


def _fault_count(n: int, fraction: float) -> int:
    if not 0 < fraction <= 1:
        raise ValueError("fault_fraction must be in (0, 1]")
    return max(1, min(n, round(n * fraction)))


def build_factor_model(
    n: int,
    topology: str,
    seed: int,
    *,
    tightness: float = 0.5,
    fault_fraction: float = 0.25,
    regime: str = "ambiguous",
):
    if tightness not in (0.5, 0.75):
        raise ValueError("tightness must be 0.5 or 0.75")
    if regime not in ("identified", "ambiguous"):
        raise ValueError("regime must be identified or ambiguous")
    rng = random.Random(seed)
    edges = make_graph(n, topology, seed)
    planted = tuple(rng.choice(("0", "1")) for _ in range(n))
    fault_vars = tuple(
        f"x{i}" for i in sorted(
            range(n), key=lambda i: (-sum(i in edge for edge in edges), i)
        )[:_fault_count(n, fault_fraction)]
    )
    fault_set = set(fault_vars)
    domains = {
        f"x{i}": ((planted[i],) if regime == "identified" and f"x{i}" in fault_set
                  else ("0", "1"))
        for i in range(n)
    }
    constraints = []
    for index, (left, right) in enumerate(edges):
        planted_pair = (planted[left], planted[right])
        complement_pair = (
            "1" if planted[left] == "0" else "0",
            "1" if planted[right] == "0" else "0",
        )
        allowed = {planted_pair, complement_pair}
        if tightness == 0.75:
            remaining = [
                pair for pair in itertools.product(("0", "1"), repeat=2)
                if pair not in allowed
            ]
            allowed.add(rng.choice(remaining))
        constraints.append(Constraint(
            (f"x{left}", f"x{right}"), frozenset(allowed)
        ))
    csp = FiniteCSP(domains, constraints)
    metadata = {
        "n_variables": n,
        "n_factors": len(edges),
        "topology": topology,
        "tightness": tightness,
        "fault_fraction": fault_fraction,
        "fault_variable_count": len(fault_vars),
        "regime": regime,
        "min_fill_width": min_fill_width(n, edges),
        "cartesian_assignments": 2 ** sum(len(v) == 2 for v in domains.values()),
        "factor_graph_edges": [list(edge) for edge in edges],
    }
    return csp, fault_vars, metadata


def _diagnosis(assignment: dict[str, str], fault_vars: tuple[str, ...]) -> frozenset[str]:
    return frozenset(f"f_{name}" for name in fault_vars if assignment[name] == "1")


def enumerate_diagnoses(csp: FiniteCSP, fault_vars: tuple[str, ...]) -> dict[str, Any]:
    names = tuple(csp.domains)
    values = tuple(csp.domains[name] for name in names)
    diagnosis_sets: set[frozenset[str]] = set()
    valid_worlds = 0
    for row in itertools.product(*values):
        assignment = dict(zip(names, row))
        valid = True
        for constraint in csp.constraints:
            factor_row = tuple(assignment[name] for name in constraint.variables)
            if factor_row not in constraint.allowed:
                valid = False
                break
        if valid:
            valid_worlds += 1
            diagnosis_sets.add(_diagnosis(assignment, fault_vars))
    status = (
        "MODEL_VIOLATION" if valid_worlds == 0 else
        "IDENTIFIED" if len(diagnosis_sets) == 1 else "AMBIGUOUS"
    )
    return {
        "status": status,
        "valid_worlds": valid_worlds,
        "diagnosis_count": len(diagnosis_sets),
        "materialized_worlds": valid_worlds,
    }


def symbolic_diagnosis(
    csp: FiniteCSP, fault_vars: tuple[str, ...], *, max_nodes: int = 200_000
) -> dict[str, Any]:
    first = csp.find(max_nodes=max_nodes)
    if not first.complete:
        return {"status": "UNKNOWN", "visited_nodes": first.visited_nodes}
    if first.assignment is None:
        return {"status": "MODEL_VIOLATION", "visited_nodes": first.visited_nodes}
    first_set = _diagnosis(first.assignment, fault_vars)
    alternative = csp.find(
        lambda assignment: _diagnosis(assignment, fault_vars) != first_set,
        max_nodes=max_nodes,
    )
    visited = first.visited_nodes + alternative.visited_nodes
    if not alternative.complete:
        status = "UNKNOWN"
    elif alternative.assignment is None:
        status = "IDENTIFIED"
    else:
        status = "AMBIGUOUS"
    return {
        "status": status,
        "visited_nodes": visited,
        "first_diagnosis": sorted(first_set),
        "alternative_diagnosis": (
            sorted(_diagnosis(alternative.assignment, fault_vars))
            if alternative.assignment is not None else []
        ),
    }


def _measure(function):
    tracemalloc.start()
    start = time.perf_counter()
    try:
        result = function()
        elapsed = time.perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, elapsed, peak


def run_benchmark(
    sizes=(8, 12, 16),
    topologies=("bandwidth2", "random_fixed_m"),
    tightnesses=(0.5, 0.75),
    fault_fractions=(0.25, 0.5),
    *, families: int = 2, seed: int = 20261222,
    max_nodes: int = 200_000,
) -> dict[str, Any]:
    if families < 1:
        raise ValueError("families must be positive")
    rows = []
    for n in sizes:
        for topology in topologies:
            for tightness in tightnesses:
                for fault_fraction in fault_fractions:
                    for family in range(families):
                        regime = "identified" if family % 2 == 0 else "ambiguous"
                        case_seed = (
                            seed + n * 100003 + family * 1009
                            + int(tightness * 100) * 17
                            + int(fault_fraction * 100) * 31
                            + (0 if topology == "bandwidth2" else 7919)
                        )
                        csp, fault_vars, metadata = build_factor_model(
                            n, topology, case_seed, tightness=tightness,
                            fault_fraction=fault_fraction, regime=regime,
                        )
                        enum, enum_seconds, enum_peak = _measure(
                            lambda: enumerate_diagnoses(csp, fault_vars)
                        )
                        symbolic, symbolic_seconds, symbolic_peak = _measure(
                            lambda: symbolic_diagnosis(
                                csp, fault_vars, max_nodes=max_nodes
                            )
                        )
                        rows.append({
                            "case_id": (
                                f"n{n}_{topology}_t{tightness}_f{fault_fraction}_r{family}"
                            ),
                            **metadata,
                            "enumeration": {
                                **enum, "seconds": round(enum_seconds, 6),
                                "peak_traced_bytes": enum_peak,
                            },
                            "symbolic": {
                                **symbolic, "seconds": round(symbolic_seconds, 6),
                                "peak_traced_bytes": symbolic_peak,
                            },
                            "statuses_match": enum["status"] == symbolic["status"],
                            "symbolic_complete": symbolic["status"] != "UNKNOWN",
                        })
    groups = {}
    for topology in topologies:
        for n in sizes:
            subset = [r for r in rows if r["topology"] == topology and r["n_variables"] == n]
            groups[f"{topology}_n{n}"] = {
                "cases": len(subset),
                "median_min_fill_width": statistics.median(r["min_fill_width"] for r in subset),
                "median_cartesian_assignments": int(statistics.median(
                    r["cartesian_assignments"] for r in subset
                )),
                "median_enumeration_seconds": round(statistics.median(
                    r["enumeration"]["seconds"] for r in subset
                ), 6),
                "median_symbolic_seconds": round(statistics.median(
                    r["symbolic"]["seconds"] for r in subset
                ), 6),
                "median_enumeration_peak_bytes": int(statistics.median(
                    r["enumeration"]["peak_traced_bytes"] for r in subset
                )),
                "median_symbolic_peak_bytes": int(statistics.median(
                    r["symbolic"]["peak_traced_bytes"] for r in subset
                )),
                "status_agreement_rate": sum(r["statuses_match"] for r in subset) / len(subset),
                "symbolic_completion_rate": sum(r["symbolic_complete"] for r in subset) / len(subset),
            }
    return {
        "protocol": "m7_controlled_factor_graph_complexity_v1",
        "seed": seed,
        "families_per_cell": families,
        "max_nodes_per_symbolic_query": max_nodes,
        "design": {
            "sizes": list(sizes),
            "topologies": list(topologies),
            "factors_per_graph": "2*n-3 in both topology conditions",
            "tightnesses": list(tightnesses),
            "fault_fractions": list(fault_fractions),
            "regimes": ["identified", "ambiguous"],
            "cases": len(rows),
        },
        "group_summaries": groups,
        "rows": rows,
        "all_statuses_match": all(r["statuses_match"] for r in rows),
        "all_symbolic_complete": all(r["symbolic_complete"] for r in rows),
        "limitations": [
            "Synthetic binary factor graphs, not extracted provenance graphs or real LLM workflows.",
            "The planted-solution constraint generator is a controlled CSP family, not an empirically calibrated fault process.",
            "Min-fill induced width is a heuristic upper bound for this ordering, not exact treewidth.",
            "The generic solver uses DFS with partial factor consistency; it is not a tree-decomposition solver.",
            "Enumeration and symbolic methods share the same model; agreement tests implementation consistency, not realism.",
            "Small family counts and environment-dependent timings limit inferential claims.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", nargs="+", type=int, default=[8, 12, 16])
    parser.add_argument("--families", type=int, default=2)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--max-nodes", type=int, default=200_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(
        tuple(args.sizes), families=args.families,
        seed=args.seed, max_nodes=args.max_nodes,
    )
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
