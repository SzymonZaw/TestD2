"""M13 controlled scaling benchmark for robust diagnosis.

Compares M12 self-composition against explicit enumeration of compatible
model-worlds followed by pairwise diagnosis comparison. The generator creates
two binary latent chains per channel model, joint observations, and model-specific
diagnosis mappings. Chains increase factorized model size without assuming
independent observation channels.
"""
from __future__ import annotations

import argparse
import itertools
import json
import statistics
import time
import tracemalloc
from pathlib import Path
from typing import Any

from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP
from multiagent_ai.m12_robust_channel_diagnosis import (
    ChannelModel, robust_diagnose,
)


def make_chain_model(name: str, hidden_length: int, diagnosis_offset: int) -> ChannelModel:
    if hidden_length < 1:
        raise ValueError("hidden_length must be >= 1")

    domains: dict[str, tuple[str, ...]] = {}
    constraints: list[Constraint] = []

    for chain in ("a", "b"):
        for i in range(hidden_length + 1):
            domains[f"{chain}{i}"] = ("0", "1")
        for i in range(hidden_length):
            constraints.append(Constraint(
                (f"{chain}{i}", f"{chain}{i+1}"),
                frozenset({("0", "0"), ("1", "1")}),
            ))

    signatures = tuple(f"{a}{b}" for a in "01" for b in "01")
    diagnoses = tuple(f"fault_{i}" for i in range(4))
    domains["joint_signature"] = signatures
    domains["diagnosis"] = diagnoses

    obs_rows = frozenset(
        (a, b, f"{a}{b}") for a in "01" for b in "01"
    )
    constraints.append(Constraint(
        (f"a0", f"b0", "joint_signature"), obs_rows
    ))

    diag_rows = set()
    for a in "01":
        for b in "01":
            code = 2 * int(a) + int(b)
            diagnosis = f"fault_{(code + diagnosis_offset) % 4}"
            diag_rows.add((a, b, diagnosis))
    constraints.append(Constraint(
        (f"a{hidden_length}", f"b{hidden_length}", "diagnosis"),
        frozenset(diag_rows),
    ))

    return ChannelModel(
        name=name,
        csp=FiniteCSP(domains, constraints),
        diagnosis_var="diagnosis",
        observation_var="joint_signature",
    )


def make_model_family(model_count: int, hidden_length: int,
                      heterogeneous: bool, family: int = 0) -> tuple[ChannelModel, ...]:
    if model_count < 1:
        raise ValueError("model_count must be >= 1")
    models = []
    base_offset = (family // 2) % 4
    for i in range(model_count):
        offset = (base_offset + i) % 4 if heterogeneous else base_offset
        models.append(make_chain_model(
            f"model_{i:03d}", hidden_length, offset
        ))
    return tuple(models)


def _enumerate_compatible_worlds(model: ChannelModel, observation: str,
                                  max_nodes: int) -> tuple[list[dict[str, str]], int, bool]:
    """Enumerate all compatible assignments with partial-factor pruning."""
    csp = FiniteCSP(
        model.csp.domains,
        tuple(model.csp.constraints) + (
            Constraint((model.observation_var,), frozenset({(observation,)})),
        ),
    )
    assignment: dict[str, str] = {}
    worlds: list[dict[str, str]] = []
    visited = 0
    exhausted = False
    degree = {
        v: sum(v in factor.variables for factor in csp.constraints)
        for v in csp.domains
    }
    order = sorted(csp.domains, key=lambda v: (len(csp.domains[v]), -degree[v], v))

    def consistent() -> bool:
        for factor in csp.constraints:
            known = [(idx, assignment[var])
                     for idx, var in enumerate(factor.variables)
                     if var in assignment]
            if known and not any(
                all(row[idx] == value for idx, value in known)
                for row in factor.allowed
            ):
                return False
        return True

    def visit(depth: int) -> None:
        nonlocal visited, exhausted
        if visited >= max_nodes:
            exhausted = True
            return
        visited += 1
        if depth == len(order):
            worlds.append(dict(assignment))
            return
        var = order[depth]
        for value in csp.domains[var]:
            assignment[var] = value
            if consistent():
                visit(depth + 1)
            del assignment[var]
            if exhausted:
                return

    visit(0)
    return worlds, visited, not exhausted


def explicit_pair_enumeration(models: tuple[ChannelModel, ...],
                              observation: str,
                              max_nodes: int = 500_000) -> dict[str, Any]:
    worlds: list[tuple[str, str, str]] = []
    visited_nodes = 0
    complete = True
    for model in models:
        remaining = max_nodes - visited_nodes
        if remaining <= 0:
            complete = False
            break
        assignments, visited, model_complete = _enumerate_compatible_worlds(
            model, observation, remaining
        )
        visited_nodes += visited
        complete = complete and model_complete
        worlds.extend(
            (model.name, assignment[model.diagnosis_var], assignment[model.observation_var])
            for assignment in assignments
        )
        if not model_complete:
            break

    if not complete:
        return {
            "status": "UNKNOWN", "world_count": len(worlds),
            "pair_checks": 0, "visited_nodes": visited_nodes,
            "complete": False,
        }

    pair_checks = 0
    diagnosis_by_observation: dict[str, set[str]] = {}
    for _, diagnosis, signature in worlds:
        diagnosis_by_observation.setdefault(signature, set()).add(diagnosis)

    # Explicitly compare pairs, rather than relying only on a set cardinality.
    status = "IDENTIFIED"
    for signature, diagnoses in diagnosis_by_observation.items():
        relevant = [row for row in worlds if row[2] == signature]
        for left, right in itertools.combinations(relevant, 2):
            pair_checks += 1
            if left[1] != right[1]:
                status = "AMBIGUOUS"
                return {
                    "status": status, "world_count": len(worlds),
                    "pair_checks": pair_checks, "visited_nodes": visited_nodes,
                    "complete": True,
                    "witness_left": left, "witness_right": right,
                }

    return {
        "status": status, "world_count": len(worlds),
        "pair_checks": pair_checks, "visited_nodes": visited_nodes,
        "complete": True,
    }


def _measure(callable_):
    tracemalloc.start()
    start = time.perf_counter()
    result = callable_()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed, peak


def run_benchmark(model_counts=(2, 4, 8, 16),
                  hidden_lengths=(2, 4, 8),
                  families: int = 2,
                  max_nodes: int = 100_000,
                  enumeration_max_nodes: int = 500_000) -> dict[str, Any]:
    if families < 1:
        raise ValueError("families must be >= 1")
    rows = []
    for model_count in model_counts:
        for hidden_length in hidden_lengths:
            for family in range(families):
                heterogeneous = family % 2 == 1
                models = make_model_family(
                    model_count, hidden_length, heterogeneous, family
                )
                observation = "00"

                symbolic, symbolic_seconds, symbolic_peak = _measure(
                    lambda: robust_diagnose(
                        models, observation, max_nodes=max_nodes
                    )
                )
                enumerated, enum_seconds, enum_peak = _measure(
                    lambda: explicit_pair_enumeration(
                        models, observation, max_nodes=enumeration_max_nodes
                    )
                )

                expected = "AMBIGUOUS" if heterogeneous and model_count > 1 else "IDENTIFIED"
                rows.append({
                    "model_count": model_count,
                    "hidden_chain_length": hidden_length,
                    "hidden_variable_count_per_model": 2 * (hidden_length + 1),
                    "family": family,
                    "regime": "heterogeneous_diagnosis_maps" if heterogeneous else "consistent_diagnosis_maps",
                    "expected_status": expected,
                    "self_composition_status": symbolic.status,
                    "enumeration_status": enumerated["status"],
                    "status_match": symbolic.status == enumerated["status"],
                    "expected_match": symbolic.status == expected and enumerated["status"] == expected,
                    "self_composition_nodes": symbolic.visited_nodes,
                    "enumeration_nodes": enumerated["visited_nodes"],
                    "enumerated_worlds": enumerated["world_count"],
                    "enumerated_pairs_checked": enumerated["pair_checks"],
                    "self_composition_seconds": symbolic_seconds,
                    "enumeration_seconds": enum_seconds,
                    "self_composition_peak_bytes": symbolic_peak,
                    "enumeration_peak_bytes": enum_peak,
                    "self_composition_rationale": symbolic.rationale,
                    "enumeration_complete": enumerated["complete"],
                })

    groups = []
    keys = sorted({
        (r["model_count"], r["hidden_chain_length"], r["regime"])
        for r in rows
    })
    for model_count, hidden_length, regime in keys:
        group = [
            r for r in rows
            if (r["model_count"], r["hidden_chain_length"], r["regime"])
            == (model_count, hidden_length, regime)
        ]
        groups.append({
            "model_count": model_count,
            "hidden_chain_length": hidden_length,
            "regime": regime,
            "cases": len(group),
            "all_statuses_match": all(r["status_match"] for r in group),
            "all_expected_match": all(r["expected_match"] for r in group),
            "median_self_composition_nodes": statistics.median(
                r["self_composition_nodes"] for r in group
            ),
            "median_enumeration_nodes": statistics.median(
                r["enumeration_nodes"] for r in group
            ),
            "median_worlds": statistics.median(
                r["enumerated_worlds"] for r in group
            ),
            "median_pair_checks": statistics.median(
                r["enumerated_pairs_checked"] for r in group
            ),
            "median_self_composition_seconds": statistics.median(
                r["self_composition_seconds"] for r in group
            ),
            "median_enumeration_seconds": statistics.median(
                r["enumeration_seconds"] for r in group
            ),
            "median_self_composition_peak_bytes": statistics.median(
                r["self_composition_peak_bytes"] for r in group
            ),
            "median_enumeration_peak_bytes": statistics.median(
                r["enumeration_peak_bytes"] for r in group
            ),
        })

    completed = [r for r in rows if r["self_composition_status"] != "UNKNOWN"]
    return {
        "protocol": "m13_robust_diagnosis_self_composition_vs_pair_enumeration_v1",
        "families_per_cell": families,
        "model_counts": list(model_counts),
        "hidden_chain_lengths": list(hidden_lengths),
        "cases": len(rows),
        "status_match_rate": (
            sum(r["status_match"] for r in rows) / len(rows) if rows else 1.0
        ),
        "expected_match_rate": (
            sum(r["expected_match"] for r in rows) / len(rows) if rows else 1.0
        ),
        "self_composition_unknown_cases": sum(
            r["self_composition_status"] == "UNKNOWN" for r in rows
        ),
        "enumeration_unknown_cases": sum(
            r["enumeration_status"] == "UNKNOWN" for r in rows
        ),
        "all_completed_statuses_match": all(r["status_match"] for r in completed),
        "groups": groups,
        "rows": rows,
        "limitations": [
            "Synthetic equality-chain CSPs; not empirical agent traces.",
            "Only two joint binary observation chains are modeled.",
            "The diagnosis mapping is deliberately varied across models to create identifiable and ambiguous regimes.",
            "The enumerator uses partial-factor pruning; it is explicit world enumeration, not raw Cartesian enumeration.",
            "The experiment compares one finite DFS implementation with another explicit enumeration strategy, not with SAT/SMT or BDD solvers.",
            "Small family counts and wall-clock measurements are exploratory; repeat with more families and confidence intervals.",
            "The model family is assumed closed; omitted real-world channel models are outside the certificate."
        ]
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-counts", nargs="+", type=int, default=[2, 4, 8, 16])
    parser.add_argument("--hidden-lengths", nargs="+", type=int, default=[2, 4, 8])
    parser.add_argument("--families", type=int, default=2)
    parser.add_argument("--max-nodes", type=int, default=100_000)
    parser.add_argument("--enumeration-max-nodes", type=int, default=500_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(
        model_counts=args.model_counts,
        hidden_lengths=args.hidden_lengths,
        families=args.families,
        max_nodes=args.max_nodes,
        enumeration_max_nodes=args.enumeration_max_nodes,
    )
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
