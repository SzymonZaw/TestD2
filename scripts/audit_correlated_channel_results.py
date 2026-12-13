#!/usr/bin/env python3
"""Validate and summarize a correlated-channel supervisor result artifact."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_SCHEMA = "vla-team-correlated-channel-supervisor-grid-0.1"
EXPECTED_POLICIES = {
    "or_stop",
    "unknown_hold",
    "hazard_evidence_rollback",
    "legacy_fail_closed_rollback",
    "bounded_wait_recovery",
}


def audit_result(data: dict[str, Any]) -> dict[str, Any]:
    if data.get("schema_version") != EXPECTED_SCHEMA:
        raise ValueError(f"unsupported schema_version: {data.get('schema_version')!r}")
    design = data.get("design")
    scenarios = data.get("scenarios")
    if not isinstance(design, dict) or not isinstance(scenarios, list):
        raise ValueError("artifact must contain design object and scenarios list")
    expected_count = len(design.get("shared_cause_grid", [])) * len(
        design.get("independent_dropout_grid", [])
    )
    if expected_count < 1 or len(scenarios) != expected_count:
        raise ValueError("scenario count does not match the declared parameter grid")
    if design.get("scenario_count") != expected_count:
        raise ValueError("design.scenario_count does not match parameter grid")
    seed_count = design.get("seed_count")
    if not isinstance(seed_count, int) or seed_count < 1:
        raise ValueError("design.seed_count must be a positive integer")

    rows = []
    seen = set()
    for scenario in scenarios:
        shared = scenario.get("cross_channel_common_miss_probability")
        dropout = scenario.get("independent_common_dropout_probability")
        key = (shared, dropout)
        if key in seen:
            raise ValueError(f"duplicate scenario: {key}")
        seen.add(key)
        report = scenario.get("report", {})
        per_seed = report.get("per_seed", [])
        summary = report.get("summary", {})
        diagnosis = report.get("shared_cause_diagnosis_summary", {})
        if len(per_seed) != seed_count:
            raise ValueError(f"scenario {key} has {len(per_seed)} seeds; expected {seed_count}")
        if set(summary) != EXPECTED_POLICIES:
            raise ValueError(f"scenario {key} policy set mismatch")
        if not diagnosis:
            raise ValueError(f"scenario {key} missing shared-cause diagnosis summary")

        row = {
            "cross_channel_common_miss_probability": shared,
            "independent_common_dropout_probability": dropout,
            "policies": {},
            "shared_cause_steps_mean": diagnosis.get("shared_cause_steps", {}).get("mean"),
            "shared_cause_ambiguous_fraction_mean": diagnosis.get(
                "ambiguous_signature_fraction", {}
            ).get("mean"),
            "shared_cause_identified_fraction_mean": diagnosis.get(
                "identified_signature_fraction", {}
            ).get("mean"),
        }
        for policy in sorted(EXPECTED_POLICIES):
            metrics = summary[policy]
            row["policies"][policy] = {
                "unsafe_attempt_rate_mean": metrics["unsafe_attempt_rate"]["mean"],
                "unsafe_attempt_rate_eligible_mean": metrics[
                    "unsafe_attempt_rate_eligible"
                ]["mean"],
                "task_completion_fraction_mean": metrics[
                    "task_completion_fraction"
                ]["mean"],
                "stopped_fraction_mean": metrics["stopped_fraction"]["mean"],
            }
        rows.append(row)

    if seen != {
        (shared, dropout)
        for shared in design["shared_cause_grid"]
        for dropout in design["independent_dropout_grid"]
    }:
        raise ValueError("observed scenarios do not cover the declared parameter grid")

    rows.sort(key=lambda r: (
        r["cross_channel_common_miss_probability"],
        r["independent_common_dropout_probability"],
    ))
    return {
        "audit_schema": "vla-team-correlated-channel-result-audit-0.1",
        "valid": True,
        "design": design,
        "scenario_count": len(rows),
        "seed_count_per_scenario": seed_count,
        "policy_names": sorted(EXPECTED_POLICIES),
        "scenarios": rows,
        "limitations": [
            "This validates artifact structure and summarizes reported metrics; it does not independently rerun the experiment.",
            "Synthetic simulator metrics are not physical-robot safety evidence.",
            "An observationally ambiguous signature must not be interpreted as causal identification.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    data = json.loads(raw)
    report = audit_result(data)
    report["input_file"] = args.input.name
    report["input_sha256"] = hashlib.sha256(raw).hexdigest()
    rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
