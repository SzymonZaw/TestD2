"""M6: structural provenance-graph complexity benchmark.

Compares explicit finite-world enumeration with generic symbolic diagnosis
on the same uncertain provenance DAGs. Unlike M4/M5, diagnosis is computed
from graph reachability and latent source/registry variables; it does not use
the fixture-specific _faults() function or nuisance-variable pruning.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import statistics
import time
import tracemalloc
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP


@dataclass(frozen=True)
class Edge:
    edge_id: str
    source: str
    target: str
    observed: bool
    group: str | None


@dataclass(frozen=True)
class ProvenanceModel:
    csp: FiniteCSP
    roots: tuple[str, ...]
    evidence: tuple[str, ...]
    nodes: tuple[str, ...]
    edges: tuple[Edge, ...]
    root_fault_vars: tuple[tuple[str, str], ...]
    group_vars: tuple[tuple[str, str], ...]
    metadata: dict[str, Any]


def _has_path(adjacency: dict[str, list[str]], start: str, target: str) -> bool:
    pending = [start]
    seen = set()
    while pending:
        node = pending.pop()
        if node == target:
            return True
        if node in seen:
            continue
        seen.add(node)
        pending.extend(adjacency.get(node, ()))
    return False


def _frontier_width(nodes: tuple[str, ...], edges: tuple[Edge, ...]) -> int:
    position = {node: i for i, node in enumerate(nodes)}
    width = 0
    for cut in range(len(nodes) - 1):
        crossing = sum(position[e.source] <= cut < position[e.target] for e in edges)
        width = max(width, crossing)
    return width


def _path_edges(edges: tuple[Edge, ...], start: str, target: str) -> list[Edge] | None:
    adjacency: dict[str, list[Edge]] = {}
    for edge in edges:
        adjacency.setdefault(edge.source, []).append(edge)

    def visit(node: str, seen: set[str]) -> list[Edge] | None:
        if node == target:
            return []
        for edge in adjacency.get(node, ()):
            if edge.target in seen:
                continue
            suffix = visit(edge.target, seen | {edge.target})
            if suffix is not None:
                return [edge, *suffix]
        return None

    return visit(start, {start})


def build_provenance_model(width: int, seed: int) -> ProvenanceModel:
    """Create one reproducible DAG with shared latent registry channels.

    width controls roots, intermediate nodes and graph branching. Every edge
    is a candidate true relation; observed=False means the relation is absent
    from the recorded provenance, while observed=True with edge_state=0 is a
    potentially false reported relation.
    """
    if width < 1 or width > 6:
        raise ValueError("width must be between 1 and 6")
    rng = random.Random(seed)
    root_count = 2 + width // 2
    internal_count = 1 + width
    evidence_count = 1 + width // 3
    roots = tuple(f"R{i}" for i in range(root_count))
    internal = tuple(f"D{i}" for i in range(internal_count))
    evidence = tuple(f"E{i}" for i in range(evidence_count))
    nodes = roots + internal + evidence

    edges_raw: list[tuple[str, str]] = []
    prior = list(roots)
    for node in internal:
        count = min(len(prior), 1 + rng.randrange(2))
        parents = rng.sample(prior, count)
        edges_raw.extend((parent, node) for parent in parents)
        prior.append(node)
    for node in evidence:
        count = min(len(prior), 2 + rng.randrange(2))
        parents = rng.sample(prior, count)
        edges_raw.extend((parent, node) for parent in parents)

    group_count = min(max(1, width // 2), max(1, len(edges_raw) // 3))
    group_names = tuple(f"G{i}" for i in range(group_count))
    grouped_indices: set[int] = set()
    edge_groups: dict[int, str] = {}
    if len(edges_raw) >= 2:
        chosen = rng.sample(range(len(edges_raw)), min(len(edges_raw), group_count * 2))
        for index, edge_index in enumerate(chosen):
            group = group_names[index % group_count]
            edge_groups[edge_index] = group
            grouped_indices.add(edge_index)

    edges = tuple(
        Edge(
            edge_id=f"edge_{i:02d}",
            source=source,
            target=target,
            observed=(rng.random() >= 0.22),
            group=edge_groups.get(i),
        )
        for i, (source, target) in enumerate(edges_raw)
    )

    domains: dict[str, tuple[str, ...]] = {}
    constraints: list[Constraint] = []
    regime = "identified" if seed % 2 == 0 else "ambiguous"
    selected_root = None
    forced_path_edge_ids: set[str] = set()
    if regime == "identified":
        for root in roots:
            path = next(
                (_path_edges(edges, root, target) for target in evidence
                 if _path_edges(edges, root, target) is not None),
                None,
            )
            if path is not None:
                selected_root = root
                forced_path_edge_ids = {edge.edge_id for edge in path}
                break
        if selected_root is None:
            raise RuntimeError("generated DAG has no root-to-evidence path")

    root_fault_vars = tuple((root, f"fault_{root}") for root in roots)
    for root, variable in root_fault_vars:
        if regime == "identified":
            domains[variable] = ("1",) if root == selected_root else ("0",)
        else:
            domains[variable] = ("0", "1")

    group_vars = tuple((group, f"registry_{group}") for group in group_names)
    for _, variable in group_vars:
        domains[variable] = ("clean",) if regime == "identified" else ("clean", "corrupt")

    for edge in edges:
        variable = edge.edge_id
        if edge.edge_id in forced_path_edge_ids:
            domains[variable] = ("1",)
        else:
            domains[variable] = ("0", "1")
        if edge.group is not None:
            registry_var = dict(group_vars)[edge.group]
            constraints.append(Constraint(
                (variable, registry_var),
                frozenset({("1", "clean"), ("0", "corrupt")}),
            ))

    csp = FiniteCSP(domains, constraints)
    metadata = {
        "width_parameter": width,
        "regime": regime,
        "node_count": len(nodes),
        "root_count": len(roots),
        "intermediate_count": len(internal),
        "evidence_count": len(evidence),
        "edge_count": len(edges),
        "observed_edge_count": sum(edge.observed for edge in edges),
        "unobserved_candidate_edge_count": sum(not edge.observed for edge in edges),
        "correlation_group_count": len(group_names),
        "correlated_edge_count": len(grouped_indices),
        "max_indegree": max(
            (sum(edge.target == node for edge in edges) for node in nodes),
            default=0,
        ),
        "frontier_width": _frontier_width(nodes, edges),
        "variable_count": len(domains),
        "cartesian_assignments": __import__("math").prod(len(v) for v in domains.values()),
    }
    return ProvenanceModel(
        csp, roots, evidence, nodes, edges, root_fault_vars, group_vars, metadata
    )


def diagnosis(model: ProvenanceModel, assignment: dict[str, str]) -> frozenset[str]:
    """Return the active root faults and relevant common registry faults."""
    adjacency: dict[str, list[str]] = {}
    active_edges: list[Edge] = []
    for edge in model.edges:
        if assignment[edge.edge_id] == "1":
            adjacency.setdefault(edge.source, []).append(edge.target)
            active_edges.append(edge)

    result: set[str] = set()
    for root, variable in model.root_fault_vars:
        if assignment[variable] != "1":
            continue
        if any(_has_path(adjacency, root, target) for target in model.evidence):
            result.add(f"f_{root}")

    # A shared registry fault is diagnosable only when at least one edge in
    # that channel lies on a structural root-to-evidence route.
    structural: dict[str, list[str]] = {}
    for edge in model.edges:
        structural.setdefault(edge.source, []).append(edge.target)
    for group, variable in model.group_vars:
        if assignment[variable] != "corrupt":
            continue
        relevant = False
        for edge in model.edges:
            if edge.group != group:
                continue
            upstream = any(_has_path(structural, root, edge.source) for root in model.roots)
            downstream = any(_has_path(structural, edge.target, target) for target in model.evidence)
            if upstream and downstream:
                relevant = True
                break
        if relevant:
            result.add(f"f_registry_{group}")
    return frozenset(result)


def _satisfies(model: ProvenanceModel, assignment: dict[str, str]) -> bool:
    for constraint in model.csp.constraints:
        row = tuple(assignment[name] for name in constraint.variables)
        if row not in constraint.allowed:
            return False
    return True


def explicit_enumeration(model: ProvenanceModel) -> dict[str, Any]:
    names = tuple(model.csp.domains)
    values = tuple(model.csp.domains[name] for name in names)
    diagnosis_sets: set[frozenset[str]] = set()
    valid_worlds = 0
    false_observed = 0
    true_unobserved = 0
    for row in itertools.product(*values):
        assignment = dict(zip(names, row))
        if not _satisfies(model, assignment):
            continue
        valid_worlds += 1
        diagnosis_sets.add(diagnosis(model, assignment))
        false_observed += sum(
            edge.observed and assignment[edge.edge_id] == "0"
            for edge in model.edges
        )
        true_unobserved += sum(
            (not edge.observed) and assignment[edge.edge_id] == "1"
            for edge in model.edges
        )
    status = (
        "MODEL_VIOLATION" if valid_worlds == 0 else
        "IDENTIFIED" if len(diagnosis_sets) == 1 else "AMBIGUOUS"
    )
    return {
        "status": status,
        "valid_worlds": valid_worlds,
        "diagnosis_count": len(diagnosis_sets),
        "materialized_worlds": valid_worlds,
        "mean_false_observed_edges": (
            false_observed / valid_worlds if valid_worlds else None
        ),
        "mean_true_unobserved_edges": (
            true_unobserved / valid_worlds if valid_worlds else None
        ),
    }


def symbolic_diagnosis(
    model: ProvenanceModel, *, max_nodes: int = 200_000
) -> dict[str, Any]:
    """Find one diagnosis, then search for a different diagnosis.

    This is generic over ProvenanceModel.diagnosis; no M4 fixture-specific
    fault map or nuisance-variable pruning is used.
    """
    first = model.csp.find(max_nodes=max_nodes)
    if not first.complete:
        return {"status": "UNKNOWN", "visited_nodes": first.visited_nodes,
                "diagnosis_count_lower_bound": 0}
    if first.assignment is None:
        return {"status": "MODEL_VIOLATION", "visited_nodes": first.visited_nodes,
                "diagnosis_count_lower_bound": 0}
    first_diagnosis = diagnosis(model, first.assignment)
    alternative = model.csp.find(
        lambda assignment: diagnosis(model, assignment) != first_diagnosis,
        max_nodes=max_nodes,
    )
    visited = first.visited_nodes + alternative.visited_nodes
    if not alternative.complete:
        status = "UNKNOWN"
        count = 1
    elif alternative.assignment is None:
        status = "IDENTIFIED"
        count = 1
    else:
        status = "AMBIGUOUS"
        count = 2
    return {
        "status": status,
        "visited_nodes": visited,
        "diagnosis_count_lower_bound": count,
        "first_diagnosis": sorted(first_diagnosis),
        "alternative_diagnosis": (
            sorted(diagnosis(model, alternative.assignment))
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
    widths=(1, 2, 3, 4), *, families: int = 2, seed: int = 20261222,
    max_nodes: int = 200_000,
) -> dict[str, Any]:
    if families < 1:
        raise ValueError("families must be positive")
    rows = []
    for width in widths:
        for family in range(families):
            model = build_provenance_model(width, seed + width * 1009 + family)
            enum, enum_seconds, enum_peak = _measure(
                lambda: explicit_enumeration(model)
            )
            symbolic, symbolic_seconds, symbolic_peak = _measure(
                lambda: symbolic_diagnosis(model, max_nodes=max_nodes)
            )
            rows.append({
                "family_id": f"w{width}_f{family}",
                **model.metadata,
                "enumeration": {
                    **enum,
                    "seconds": round(enum_seconds, 6),
                    "peak_traced_bytes": enum_peak,
                },
                "symbolic": {
                    **symbolic,
                    "seconds": round(symbolic_seconds, 6),
                    "peak_traced_bytes": symbolic_peak,
                },
                "statuses_match": enum["status"] == symbolic["status"],
                "symbolic_complete": symbolic["status"] != "UNKNOWN",
            })
    by_width = []
    for width in widths:
        subset = [row for row in rows if row["width_parameter"] == width]
        by_width.append({
            "width_parameter": width,
            "families": len(subset),
            "median_cartesian_assignments": int(statistics.median(
                row["cartesian_assignments"] for row in subset
            )),
            "median_valid_worlds": int(statistics.median(
                row["enumeration"]["valid_worlds"] for row in subset
            )),
            "median_enumeration_seconds": round(statistics.median(
                row["enumeration"]["seconds"] for row in subset
            ), 6),
            "median_symbolic_seconds": round(statistics.median(
                row["symbolic"]["seconds"] for row in subset
            ), 6),
            "median_enumeration_peak_bytes": int(statistics.median(
                row["enumeration"]["peak_traced_bytes"] for row in subset
            )),
            "median_symbolic_peak_bytes": int(statistics.median(
                row["symbolic"]["peak_traced_bytes"] for row in subset
            )),
            "status_agreement_rate": (
                sum(row["statuses_match"] for row in subset) / len(subset)
            ),
            "symbolic_completion_rate": (
                sum(row["symbolic_complete"] for row in subset) / len(subset)
            ),
            "median_frontier_width": statistics.median(
                row["frontier_width"] for row in subset
            ),
        })
    return {
        "protocol": "m6_structural_provenance_graph_complexity_v1",
        "seed": seed,
        "families_per_width": families,
        "max_nodes_per_symbolic_query": max_nodes,
        "width_summaries": by_width,
        "rows": rows,
        "all_statuses_match": all(row["statuses_match"] for row in rows),
        "all_symbolic_complete": all(row["symbolic_complete"] for row in rows),
        "limitations": [
            "Synthetic finite DAGs; no LLM extraction or real document corpus.",
            "The edge-state and registry-channel model is a controlled abstraction, not a calibrated error model.",
            "Enumeration and symbolic search use the same finite model; agreement validates implementation consistency, not model realism.",
            "Python timings and tracemalloc peaks are environment-dependent.",
            "The symbolic solver uses generic DFS with partial constraint checks; no SAT/SMT, BDD, tree-decomposition or probabilistic inference.",
            "The reported frontier width is a graph-structure descriptor, not a proven treewidth or complexity bound.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--widths", nargs="+", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--families", type=int, default=2)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--max-nodes", type=int, default=200_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(
        tuple(args.widths), families=args.families,
        seed=args.seed, max_nodes=args.max_nodes,
    )
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
