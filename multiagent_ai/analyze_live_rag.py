"""Analyze a paired live-RAG report with case-clustered uncertainty intervals."""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Any

from .paired_stats import cluster_bootstrap_difference


def analyze_report(report: dict[str, Any], *, bootstrap_samples: int = 10000,
                   seed: int = 20261222) -> dict[str, Any]:
    episodes = report.get("episodes", [])
    policies = report.get("policies", [])
    if not episodes or not policies:
        raise ValueError("Report must contain episodes and policy names.")
    summaries = {}
    for policy in policies:
        rows = [r for r in episodes if r["policy"] == policy]
        n = len(rows)
        answered = [r for r in rows if not r.get("abstained", True)]
        usage_totals: dict[str, int] = {}
        for row in rows:
            for key, value in (row.get("usage") or {}).items():
                if isinstance(value, int):
                    usage_totals[key] = usage_totals.get(key, 0) + value
        summaries[policy] = {
            "case_repetitions": n,
            "unique_cases": len({r["case_id"] for r in rows}),
            "coverage": len(answered) / n if n else 0.0,
            "exact_match_all_case_repetitions": sum(bool(r.get("exact_match")) for r in rows) / n if n else 0.0,
            "exact_match_among_answered": (
                sum(bool(r.get("exact_match")) for r in answered) / len(answered)
                if answered else None
            ),
            "abstention_rate": 1 - len(answered) / n if n else 0.0,
            "usage_totals": usage_totals,
        }
    comparisons = {}
    for a, b in itertools.combinations(policies, 2):
        comparisons[f"{a}__vs__{b}"] = {
            "correctness": cluster_bootstrap_difference(
                episodes, policy_a=a, policy_b=b, outcome_key="exact_match",
                bootstrap_samples=bootstrap_samples, seed=seed,
            ),
            "abstention": cluster_bootstrap_difference(
                episodes, policy_a=a, policy_b=b, outcome_key="abstained",
                bootstrap_samples=bootstrap_samples, seed=seed,
            ),
        }
    return {
        "protocol": "paired_live_rag_clustered_analysis_v1",
        "source_protocol": report.get("protocol"),
        "benchmark_sha256": report.get("benchmark_sha256"),
        "seed": seed,
        "bootstrap_samples": bootstrap_samples,
        "per_policy": summaries,
        "paired_comparisons": comparisons,
        "interpretation_limits": [
            "Exact match is a strict proxy, not a semantic correctness judgment.",
            "Abstention is reported separately; zero coverage is not evidence of success.",
            "Bootstrap resampling is clustered by case_id, preserving repeated runs within a case.",
            "With only nine benchmark cases, confidence intervals are descriptive and unstable.",
            "Unsupported answers, citation support, false attribution and unsafe continuation require blinded human annotations.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze paired live multi-agent RAG results.")
    parser.add_argument("--report", required=True, help="JSON output from multiagent_ai.live_rag.")
    parser.add_argument("--output", default="results/live-rag-analysis.json")
    parser.add_argument("--bootstrap-samples", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()
    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    result = analyze_report(report, bootstrap_samples=args.bootstrap_samples, seed=args.seed)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\\n",
                                 encoding="utf-8")
    print(json.dumps(result["per_policy"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
