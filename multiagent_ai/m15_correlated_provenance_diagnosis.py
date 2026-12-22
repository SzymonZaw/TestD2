"""M15: diagnosis under correlated information and uncertain provenance.

A finite synthetic benchmark. The hidden world contains a source-cause mode,
true lineage-edge state, and document-version state. Observation channels may
collapse distinct causes, omit or invent lineage edges, or falsely attest a
stale version. M12's robust diagnosis is compared with deliberately restricted
assumption families.
"""
from __future__ import annotations

import argparse
import itertools
import json
import statistics
import time
from pathlib import Path
from typing import Any

from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP
from multiagent_ai.m12_robust_channel_diagnosis import ChannelModel, robust_diagnose


REPORT_MODES = ("honest", "shared_collision")
EDGE_MODES = ("exact", "omit_present", "false_present")
VERSION_MODES = ("exact", "false_current")


def _diagnosis(cause: str, edge: str, version: str) -> str:
    faults = []
    faults.append("common_source" if cause == "shared" else "independent_sources")
    if edge == "missing":
        faults.append("missing_lineage")
    if version == "stale":
        faults.append("stale_document")
    return "+".join(sorted(faults))


def _encode(cause: str, edge: str, version: str, report_mode: str,
            edge_mode: str, version_mode: str, attestation_mode: str,
            labels: dict[str, str]) -> str:
    if report_mode == "honest":
        reports = labels["shared_report"] if cause == "shared" else labels["independent_reports"]
    elif report_mode == "shared_collision":
        reports = labels["shared_report"]
    else:
        raise ValueError(f"unknown report mode: {report_mode}")

    if edge_mode == "exact":
        edge_obs = labels["edge_present"] if edge == "present" else labels["edge_absent"]
    elif edge_mode == "omit_present":
        edge_obs = labels["edge_absent"]
    elif edge_mode == "false_present":
        edge_obs = labels["edge_present"]
    else:
        raise ValueError(f"unknown edge mode: {edge_mode}")

    if version_mode == "exact":
        version_obs = labels["version_current"] if version == "current" else labels["version_stale"]
    elif version_mode == "false_current":
        version_obs = labels["version_current"]
    else:
        raise ValueError(f"unknown version mode: {version_mode}")
    if attestation_mode == "trusted":
        proof = f"proof=trusted:{report_mode}:{edge_mode}:{version_mode}"
    elif attestation_mode == "unavailable":
        proof = "proof=none"
    else:
        raise ValueError(f"unknown attestation mode: {attestation_mode}")
    return f"{reports};{edge_obs};{version_obs};{proof}"


def _family_labels(family: int) -> dict[str, str]:
    # Family-specific opaque tokens prevent the benchmark from depending on
    # one privileged spelling while preserving the same semantic states.
    return {
        "shared_report": f"r{family % 7}a|r{family % 7}a",
        "independent_reports": f"r{family % 7}a|r{family % 7}b",
        "edge_present": f"e{(family + 1) % 5}p",
        "edge_absent": f"e{(family + 1) % 5}x",
        "version_current": f"v{(family + 2) % 5}c",
        "version_stale": f"v{(family + 2) % 5}s",
    }


def make_channel_model(name: str, report_mode: str, edge_mode: str,
                       version_mode: str, attestation_mode: str,
                       labels: dict[str, str]) -> ChannelModel:
    if report_mode not in REPORT_MODES or edge_mode not in EDGE_MODES or version_mode not in VERSION_MODES or attestation_mode not in ("trusted", "unavailable"):
        raise ValueError("invalid channel mode")
    domains = {
        "cause": ("shared", "independent"),
        "edge_truth": ("present", "missing"),
        "version_truth": ("current", "stale"),
        "observation": tuple(sorted({
            _encode(c, e, v, report_mode, edge_mode, version_mode, attestation_mode, labels)
            for c, e, v in itertools.product(
                ("shared", "independent"), ("present", "missing"), ("current", "stale")
            )
        })),
        "diagnosis": tuple(sorted({
            _diagnosis(c, e, v)
            for c, e, v in itertools.product(
                ("shared", "independent"), ("present", "missing"), ("current", "stale")
            )
        })),
    }
    allowed = frozenset(
        (cause, edge, version,
         _encode(cause, edge, version, report_mode, edge_mode, version_mode, attestation_mode, labels),
         _diagnosis(cause, edge, version))
        for cause, edge, version in itertools.product(
            ("shared", "independent"), ("present", "missing"), ("current", "stale")
        )
    )
    csp = FiniteCSP(domains, (
        Constraint(("cause", "edge_truth", "version_truth", "observation", "diagnosis"), allowed),
    ))
    return ChannelModel(name, csp, "diagnosis", "observation")


def make_model_family(family: int) -> tuple[ChannelModel, ...]:
    labels = _family_labels(family)
    return tuple(
        make_channel_model(
            f"f{family:04d}_{report}_{edge}_{version}_{attestation}",
            report, edge, version, attestation, labels,
        )
        for report, edge, version, attestation in itertools.product(REPORT_MODES, EDGE_MODES, VERSION_MODES, ("trusted", "unavailable"))
    )


def planted_observation(family: int, cause: str, edge: str, version: str,
                        report_mode: str, edge_mode: str, version_mode: str,
                        attestation_mode: str) -> str:
    return _encode(cause, edge, version, report_mode, edge_mode, version_mode,
                   attestation_mode, _family_labels(family))


def _run(models: tuple[ChannelModel, ...], observation: str, max_nodes: int) -> dict[str, Any]:
    start = time.perf_counter()
    result = robust_diagnose(models, observation, max_nodes=max_nodes)
    return {
        "status": result.status,
        "diagnosis": result.diagnosis,
        "visited_nodes": result.visited_nodes,
        "seconds": time.perf_counter() - start,
    }


def run_benchmark(families: int = 20, max_nodes: int = 100_000) -> dict[str, Any]:
    if families < 1 or max_nodes < 1:
        raise ValueError("families and max_nodes must be positive")
    rows = []
    for family in range(families):
        all_models = make_model_family(family)
        independent = tuple(m for m in all_models if "_honest_" in m.name)
        exact_provenance = tuple(
            m for m in all_models if "_exact_exact" in m.name
        )
        combined_naive = tuple(
            m for m in all_models
            if "_honest_exact_exact" in m.name
        )
        for cause, edge, version, actual_report, actual_edge, actual_version, actual_attestation in itertools.product(
            ("shared", "independent"), ("present", "missing"), ("current", "stale"),
            REPORT_MODES, EDGE_MODES, VERSION_MODES, ("trusted", "unavailable"),
        ):
            observation = planted_observation(
                family, cause, edge, version, actual_report, actual_edge, actual_version, actual_attestation
            )
            oracle = _diagnosis(cause, edge, version)
            full = _run(all_models, observation, max_nodes)
            indep = _run(independent, observation, max_nodes)
            prov = _run(exact_provenance, observation, max_nodes)
            combined = _run(combined_naive, observation, max_nodes)
            row = {
                "family": family, "cause": cause, "edge_truth": edge,
                "version_truth": version, "actual_report_mode": actual_report,
                "actual_edge_mode": actual_edge, "actual_version_mode": actual_version, "actual_attestation_mode": actual_attestation,
                "observation": observation, "oracle_diagnosis": oracle,
                "full_robust": full, "independence_assumption": indep,
                "exact_provenance_assumption": prov, "combined_naive": combined,
            }
            for key, result in (
                ("full_robust", full), ("independence_assumption", indep),
                ("exact_provenance_assumption", prov), ("combined_naive", combined),
            ):
                row[key]["false_identification"] = (
                    result["status"] == "IDENTIFIED" and result["diagnosis"] != oracle
                )
            rows.append(row)

    methods = ("full_robust", "independence_assumption",
               "exact_provenance_assumption", "combined_naive")
    summaries = {}
    for method in methods:
        results = [r[method] for r in rows]
        identified = [x for x in results if x["status"] == "IDENTIFIED"]
        summaries[method] = {
            "identified_rate": sum(x["status"] == "IDENTIFIED" for x in results) / len(results),
            "ambiguous_rate": sum(x["status"] == "AMBIGUOUS" for x in results) / len(results),
            "model_violation_rate": sum(x["status"] == "MODEL_VIOLATION" for x in results) / len(results),
            "unknown_rate": sum(x["status"] == "UNKNOWN" for x in results) / len(results),
            "false_identification_rate_all_cases": sum(x["false_identification"] for x in results) / len(results),
            "false_identification_rate_when_identified": (
                sum(x["false_identification"] for x in results) / len(identified)
                if identified else 0.0
            ),
            "median_visited_nodes": statistics.median(x["visited_nodes"] for x in results),
            "median_seconds": statistics.median(x["seconds"] for x in results),
        }
    return {
        "protocol": "m15_correlated_provenance_diagnosis_v1",
        "families": families, "cases": len(rows), "models_per_complete_family": 24,
        "summaries": summaries, "rows": rows,
        "limitations": [
            "Finite synthetic model; not annotated real agent traces.",
            "The complete family contains only the 24 declared channel combinations.",
            "Restricted baselines are deliberately misspecified closed-world assumptions, not valid uncertainty certificates.",
            "The oracle uses planted latent state and is not available to the diagnostic methods.",
            "Opaque family tokens vary encodings but do not create independent semantic graph structures.",
            "No statistical confidence intervals are computed in this initial protocol.",
            "UNKNOWN is possible under a finite node budget; no result here is a deployment safety guarantee.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--families", type=int, default=20)
    parser.add_argument("--max-nodes", type=int, default=100_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(args.families, args.max_nodes)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
