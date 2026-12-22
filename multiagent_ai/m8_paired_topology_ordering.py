"""M8: paired topology and variable-ordering experiment for finite diagnosis.

Each topology pair shares the same planted assignment, factor count, fault
variable identities, tightness, regime, and seed. Only the graph topology
changes. Four deterministic DFS variable-ordering strategies are compared.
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

STRATEGIES = ("mrv_degree", "min_fill", "fixed", "random_fixed")


def make_graph(n: int, topology: str, seed: int) -> tuple[tuple[int, int], ...]:
    if n < 4:
        raise ValueError("n must be at least 4")
    m = 2 * n - 3
    if topology == "bandwidth2":
        edges = {(i, i + 1) for i in range(n - 1)}
        edges.update((i, i + 2) for i in range(n - 2))
        return tuple(sorted(edges))
    if topology == "random_fixed_m":
        return tuple(sorted(random.Random(seed).sample(
            list(itertools.combinations(range(n), 2)), m
        )))
    raise ValueError(f"unknown topology: {topology}")


def min_fill_order(n: int, edges: tuple[tuple[int, int], ...]):
    adjacency = {i: set() for i in range(n)}
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    order, width = [], 0
    while adjacency:
        def score(v):
            neighbors = adjacency[v]
            missing = sum(1 for a, b in itertools.combinations(neighbors, 2)
                          if b not in adjacency[a])
            return missing, len(neighbors), v
        v = min(adjacency, key=score)
        neighbors = list(adjacency[v])
        width = max(width, len(neighbors))
        for a, b in itertools.combinations(neighbors, 2):
            adjacency[a].add(b)
            adjacency[b].add(a)
        for u in neighbors:
            adjacency[u].discard(v)
        del adjacency[v]
        order.append(v)
    return tuple(order), width


def build_paired_model(n: int, topology: str, seed: int, *,
                       tightness: float, fault_fraction: float, regime: str):
    if tightness not in (0.5, 0.75):
        raise ValueError("tightness must be 0.5 or 0.75")
    if not 0 < fault_fraction <= 1:
        raise ValueError("fault_fraction must be in (0, 1]")
    if regime not in ("identified", "ambiguous"):
        raise ValueError("invalid regime")
    edges = make_graph(n, topology, seed)
    planted_rng = random.Random(seed + 104729)
    planted = tuple(planted_rng.choice(("0", "1")) for _ in range(n))
    count = max(1, min(n, round(n * fault_fraction)))
    # Fixed identities independent of graph topology or node degree.
    fault_vars = tuple(f"x{i}" for i in range(count))
    fault_set = set(fault_vars)
    domains = {
        f"x{i}": ((planted[i],) if regime == "identified" and f"x{i}" in fault_set
                  else ("0", "1"))
        for i in range(n)
    }
    factor_rng = random.Random(seed + 130363)
    constraints = []
    for left, right in edges:
        pair = (planted[left], planted[right])
        complement = ("1" if pair[0] == "0" else "0",
                      "1" if pair[1] == "0" else "0")
        allowed = {pair, complement}
        if tightness == 0.75:
            remaining = [p for p in itertools.product(("0", "1"), repeat=2)
                         if p not in allowed]
            allowed.add(factor_rng.choice(remaining))
        constraints.append(Constraint((f"x{left}", f"x{right}"),
                                      frozenset(allowed)))
    csp = FiniteCSP(domains, constraints)
    order, width = min_fill_order(n, edges)
    return csp, fault_vars, {
        "n_variables": n, "n_factors": len(edges), "topology": topology,
        "tightness": tightness, "fault_fraction": fault_fraction,
        "fault_variable_count": len(fault_vars), "fault_variables": list(fault_vars),
        "regime": regime, "min_fill_order": list(order),
        "min_fill_width": width, "planted_assignment": list(planted),
        "factor_graph_edges": [list(e) for e in edges],
        "cartesian_assignments": 2 ** sum(len(v) == 2 for v in domains.values()),
    }


def diagnosis(a: dict[str, str], fault_vars: tuple[str, ...]) -> frozenset[str]:
    return frozenset(f"f_{v}" for v in fault_vars if a[v] == "1")


def _consistent(csp: FiniteCSP, assigned: dict[str, str]) -> bool:
    for factor in csp.constraints:
        known = [(i, assigned[v]) for i, v in enumerate(factor.variables)
                 if v in assigned]
        if known and not any(all(row[i] == value for i, value in known)
                             for row in factor.allowed):
            return False
    return True


def find_world(csp: FiniteCSP, predicate, strategy: str, seed: int,
               max_nodes: int):
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy: {strategy}")
    names = tuple(csp.domains)
    degree = {v: sum(v in f.variables for f in csp.constraints) for v in names}
    min_order, _ = min_fill_order(len(names), tuple(
        tuple(int(v[1:]) for v in f.variables) for f in csp.constraints
    ))
    min_rank = {f"x{i}": rank for rank, i in enumerate(min_order)}
    fixed_rank = {v: i for i, v in enumerate(names)}
    random_names = list(names)
    random.Random(seed).shuffle(random_names)
    random_rank = {v: i for i, v in enumerate(random_names)}
    assigned: dict[str, str] = {}
    visited = 0
    exhausted = False

    def choose():
        remaining = [v for v in names if v not in assigned]
        if strategy == "mrv_degree":
            return min(remaining, key=lambda v: (
                len(csp.domains[v]), -degree[v], v))
        ranks = {"min_fill": min_rank, "fixed": fixed_rank,
                 "random_fixed": random_rank}
        return min(remaining, key=lambda v: ranks[strategy][v])

    def dfs():
        nonlocal visited, exhausted
        if visited >= max_nodes:
            exhausted = True
            return None
        visited += 1
        if len(assigned) == len(names):
            candidate = dict(assigned)
            return candidate if _consistent(csp, candidate) and predicate(candidate) else None
        var = choose()
        for value in csp.domains[var]:
            assigned[var] = value
            if _consistent(csp, assigned):
                result = dfs()
                if result is not None:
                    return result
            del assigned[var]
            if exhausted:
                return None
        return None

    found = dfs()
    return found, not exhausted, visited


def symbolic_diagnosis(csp, fault_vars, strategy, seed, max_nodes):
    first, complete, nodes1 = find_world(
        csp, lambda _: True, strategy, seed, max_nodes)
    if not complete:
        return {"status": "UNKNOWN", "visited_nodes": nodes1}
    if first is None:
        return {"status": "MODEL_VIOLATION", "visited_nodes": nodes1}
    target = diagnosis(first, fault_vars)
    second, complete2, nodes2 = find_world(
        csp, lambda a: diagnosis(a, fault_vars) != target,
        strategy, seed, max_nodes)
    status = ("UNKNOWN" if not complete2 else
              "IDENTIFIED" if second is None else "AMBIGUOUS")
    return {"status": status, "visited_nodes": nodes1 + nodes2,
            "first_diagnosis": sorted(target),
            "alternative_diagnosis": sorted(diagnosis(second, fault_vars))
            if second is not None else []}


def enumerate_diagnoses(csp, fault_vars):
    names = tuple(csp.domains)
    worlds = 0
    diagnoses = set()
    for values in itertools.product(*(csp.domains[v] for v in names)):
        a = dict(zip(names, values))
        if _consistent(csp, a):
            worlds += 1
            diagnoses.add(diagnosis(a, fault_vars))
    return {"status": ("MODEL_VIOLATION" if not worlds else
                       "IDENTIFIED" if len(diagnoses) == 1 else "AMBIGUOUS"),
            "valid_worlds": worlds, "diagnosis_count": len(diagnoses)}


def measure(fn):
    tracemalloc.start()
    start = time.perf_counter()
    try:
        result = fn()
        seconds = time.perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, seconds, peak


def _bootstrap_median_ci(values, seed, samples=1000):
    if not values:
        return [None, None]
    rng = random.Random(seed)
    estimates = [statistics.median(rng.choices(values, k=len(values)))
                 for _ in range(samples)]
    estimates.sort()
    return [round(estimates[int(0.025 * samples)], 6),
            round(estimates[min(samples - 1, int(0.975 * samples))], 6)]


def run_benchmark(sizes=(8, 12, 16), families=30, seed=20261222,
                  max_nodes=200_000, bootstrap_samples=1000):
    if families < 1:
        raise ValueError("families must be positive")
    rows = []
    for n in sizes:
        for tightness in (0.5, 0.75):
            for fault_fraction in (0.25, 0.5):
                for family in range(families):
                    regime = "identified" if family % 2 == 0 else "ambiguous"
                    case_seed = (seed + n * 100003 + family * 1009
                                 + int(tightness * 100) * 17
                                 + int(fault_fraction * 100) * 31)
                    pair_models = {}
                    for topology in ("bandwidth2", "random_fixed_m"):
                        pair_models[topology] = build_paired_model(
                            n, topology, case_seed, tightness=tightness,
                            fault_fraction=fault_fraction, regime=regime)
                    left_meta = pair_models["bandwidth2"][2]
                    right_meta = pair_models["random_fixed_m"][2]
                    assert left_meta["planted_assignment"] == right_meta["planted_assignment"]
                    assert left_meta["fault_variables"] == right_meta["fault_variables"]
                    assert left_meta["n_factors"] == right_meta["n_factors"]
                    pair_id = f"n{n}_t{tightness}_f{fault_fraction}_r{family}"
                    for topology, (csp, fault_vars, meta) in pair_models.items():
                        enum, enum_s, enum_mem = measure(
                            lambda: enumerate_diagnoses(csp, fault_vars))
                        strategies = {}
                        for strategy in STRATEGIES:
                            result, seconds, peak = measure(lambda s=strategy:
                                symbolic_diagnosis(csp, fault_vars, s,
                                                   case_seed, max_nodes))
                            strategies[strategy] = {
                                **result, "seconds": round(seconds, 6),
                                "peak_traced_bytes": peak,
                            }
                        rows.append({
                            "pair_id": pair_id, "family": family,
                            "case_seed": case_seed, **meta,
                            "enumeration": {**enum, "seconds": round(enum_s, 6),
                                            "peak_traced_bytes": enum_mem},
                            "strategies": strategies,
                            "all_strategy_statuses_match": all(
                                s["status"] == enum["status"]
                                for s in strategies.values()),
                            "all_strategies_complete": all(
                                s["status"] != "UNKNOWN" for s in strategies.values()),
                        })
    paired = {}
    for n in sizes:
        for strategy in STRATEGIES:
            diffs, node_diffs = [], []
            pairs = {}
            for row in rows:
                if row["n_variables"] != n:
                    continue
                pairs.setdefault(row["pair_id"], {})[row["topology"]] = row
            for pair in pairs.values():
                if len(pair) != 2:
                    continue
                a, b = pair["bandwidth2"], pair["random_fixed_m"]
                diffs.append(b["strategies"][strategy]["seconds"]
                             - a["strategies"][strategy]["seconds"])
                node_diffs.append(b["strategies"][strategy]["visited_nodes"]
                                  - a["strategies"][strategy]["visited_nodes"])
            paired[f"n{n}_{strategy}"] = {
                "complete_pairs": len(diffs),
                "median_random_minus_band_seconds": round(statistics.median(diffs), 6),
                "median_seconds_difference_95pct_bootstrap_ci":
                    _bootstrap_median_ci(diffs, seed + n + len(strategy),
                                         bootstrap_samples),
                "median_random_minus_band_visited_nodes":
                    statistics.median(node_diffs) if node_diffs else None,
                "median_node_difference_95pct_bootstrap_ci":
                    _bootstrap_median_ci(node_diffs, seed + n + 71,
                                         bootstrap_samples),
                "random_faster_pair_fraction": sum(d < 0 for d in diffs) / len(diffs)
                if diffs else None,
            }
    summaries = {}
    for n in sizes:
        for topology in ("bandwidth2", "random_fixed_m"):
            subset = [r for r in rows if r["n_variables"] == n
                      and r["topology"] == topology]
            summaries[f"{topology}_n{n}"] = {
                "cases": len(subset),
                "median_min_fill_width": statistics.median(
                    r["min_fill_width"] for r in subset),
                "median_valid_worlds": statistics.median(
                    r["enumeration"]["valid_worlds"] for r in subset),
                "median_enumeration_seconds": round(statistics.median(
                    r["enumeration"]["seconds"] for r in subset), 6),
                "strategy_medians_seconds": {
                    s: round(statistics.median(
                        r["strategies"][s]["seconds"] for r in subset), 6)
                    for s in STRATEGIES},
                "status_agreement_rate": sum(
                    r["all_strategy_statuses_match"] for r in subset) / len(subset),
                "completion_rate": sum(
                    r["all_strategies_complete"] for r in subset) / len(subset),
            }
    return {
        "protocol": "m8_paired_topology_variable_ordering_v1",
        "seed": seed, "families_per_cell": families,
        "max_nodes_per_symbolic_query": max_nodes,
        "design": {
            "sizes": list(sizes), "topologies": ["bandwidth2", "random_fixed_m"],
            "factors_per_graph": "2*n-3 in both topology conditions",
            "tightnesses": [0.5, 0.75], "fault_fractions": [0.25, 0.5],
            "regimes": ["identified", "ambiguous"],
            "fault_variable_selection": "fixed lowest-index variable IDs; independent of topology",
            "paired_seed": "same seed and planted assignment within each topology pair",
            "strategies": list(STRATEGIES), "pairs": len(rows) // 2,
            "cases": len(rows),
        },
        "group_summaries": summaries, "paired_topology_differences": paired,
        "all_statuses_match": all(r["all_strategy_statuses_match"] for r in rows),
        "all_strategies_complete": all(r["all_strategies_complete"] for r in rows),
        "rows": rows,
        "limitations": [
            "Synthetic binary CSPs, not extracted provenance graphs or live LLM workflows.",
            "Topology is paired, but random and band graphs can still differ in degree sequence and other graph statistics.",
            "Min-fill width is an ordering-dependent heuristic, not exact treewidth.",
            "The DFS strategies are search-order variants, not tree-decomposition or SAT/SMT solvers.",
            "The planted generator is controlled and not empirically calibrated.",
            "Bootstrap intervals describe variation across generated paired families, not production uncertainty.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", nargs="+", type=int, default=[8, 12, 16])
    parser.add_argument("--families", type=int, default=30)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--max-nodes", type=int, default=200_000)
    parser.add_argument("--bootstrap-samples", type=int, default=1000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(tuple(args.sizes), args.families, args.seed,
                           args.max_nodes, args.bootstrap_samples)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
