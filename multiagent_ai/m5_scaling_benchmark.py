"""M5: controlled scaling comparison of explicit enumeration (M3-style)
and factorized symbolic search (M4).

This is a microbenchmark, not a claim that either approach always scales better.
"""
from __future__ import annotations
import argparse, itertools, json, time, tracemalloc
from multiagent_ai.m4_symbolic_diagnosis import (
    Constraint, FiniteCSP, symbolic_audit,
)

def build_model(n_noise: int) -> FiniteCSP:
    if n_noise < 0:
        raise ValueError("n_noise must be non-negative")
    domains = {"source_mode": ("shared", "independent"),
               "registry": ("honest", "collision")}
    for i in range(n_noise):
        domains[f"noise_{i:03d}"] = ("0", "1")
    return FiniteCSP(domains, (
        Constraint(("source_mode", "registry"), frozenset({
            ("shared", "honest"), ("independent", "collision")
        })),
    ))

def explicit_enumeration(n_noise: int) -> dict[str, object]:
    csp = build_model(n_noise)
    names = tuple(csp.domains)
    values = tuple(csp.domains[n] for n in names)
    rows = []
    for vals in itertools.product(*values):
        a = dict(zip(names, vals))
        if (a["source_mode"], a["registry"]) not in {
            ("shared", "honest"), ("independent", "collision")
        }:
            continue
        faults = (("f_shared_source",) if a["source_mode"] == "shared"
                  else ("f_registry", "f_source_A", "f_source_B"))
        rows.append((tuple(sorted(a.items())), faults))
    diagnoses = {row[1] for row in rows}
    return {"world_count": len(rows),
            "status": "MODEL_VIOLATION" if not rows else
                      "IDENTIFIED" if len(diagnoses) == 1 else "AMBIGUOUS",
            "materialized_worlds": len(rows)}

def _measure(fn):
    tracemalloc.start()
    start = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed, peak

def run_benchmark(noise_sizes=(4, 8, 12, 16), max_nodes=2_000_000):
    rows = []
    for n in noise_sizes:
        enum, enum_s, enum_peak = _measure(lambda: explicit_enumeration(n))
        csp = build_model(n)
        symbolic, sym_s, sym_peak = _measure(
            lambda: symbolic_audit(csp, ((),), max_nodes=max_nodes))
        rows.append({
            "noise_variables": n,
            "cartesian_assignments": 2 ** (n + 2),
            "valid_worlds": enum["world_count"],
            "enumeration": {
                "status": enum["status"], "seconds": round(enum_s, 6),
                "peak_traced_bytes": enum_peak,
                "materialized_worlds": enum["materialized_worlds"],
            },
            "symbolic": {
                "status": symbolic.status,
                "coverage_verified": symbolic.coverage_verified,
                "seconds": round(sym_s, 6),
                "peak_traced_bytes": sym_peak,
                "visited_nodes": symbolic.visited_nodes,
            },
            "statuses_match": enum["status"] == symbolic.status,
        })
    return {
        "protocol": "m5_enumeration_vs_symbolic_scaling_v2",
        "max_nodes": max_nodes,
        "rows": rows,
        "all_statuses_match": all(r["statuses_match"] for r in rows),
        "caveat": ("Single-process Python microbenchmark; timings and traced memory "
                   "are environment-dependent. Coverage pruning exploits the "
                   "candidate-cube structure; alternative-diagnosis search can "
                   "still be exponential in general."),
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--noise-sizes", nargs="+", type=int, default=[4, 8, 12, 16])
    parser.add_argument("--max-nodes", type=int, default=2_000_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(tuple(args.noise_sizes), args.max_nodes)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        from pathlib import Path
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
