"""CLI for the synthetic multi-agent provenance diagnosis benchmark."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from multiagent_ai.benchmark import run_benchmark, write_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run synthetic provenance-aware diagnosis benchmark.")
    parser.add_argument("--episodes-per-scenario", type=int, default=100)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--observation-noise", type=float, default=0.0)
    parser.add_argument("--provenance-attack", choices=("none", "spoofed_origin", "missing_lineage"), default="none")
    parser.add_argument("--output", default="reports/multiagent-ai-provenance-benchmark.json")
    args = parser.parse_args()
    report = run_benchmark(
        episodes_per_scenario=args.episodes_per_scenario,
        seed=args.seed,
        observation_noise=args.observation_noise,
        provenance_attack=args.provenance_attack,
    )
    write_report(report, args.output)
    print(f"wrote {args.output}")
    print(f"episodes={report['episodes']} scenarios={report['scenario_count']}")
    for method, intervals in report["paired_bootstrap"]["per_method_intervals"].items():
        print(f"{method} 95% CIs:")
        for metric, result in intervals.items():
            low, high = result["ci_95_percentile"]
            print(f"  {metric}: {result['estimate']:.3f} [{low:.3f}, {high:.3f}]")
    print("Paired differences vs provenance_aware (method - provenance_aware):")
    for method, intervals in report["paired_bootstrap"]["paired_differences_vs_provenance_aware"].items():
        unsupported = intervals["unsupported_identification_rate"]
        low, high = unsupported["ci_95_percentile"]
        print(f"  {method} unsupported-identification difference: {unsupported['estimate']:.3f} [{low:.3f}, {high:.3f}]")
    for method, metrics in report["baselines"].items():
        print(
            f"{method}: F1={metrics['detection_f1']:.3f}, "
            f"identified={metrics['identification_coverage']:.3f}, "
            f"false_attributions={metrics['false_attributions']}, "
            f"unsupported_identifications={metrics['unsupported_identifications']}, "
            f"unsafe_continuations={metrics['unsafe_continuations_after_safety_gate']}"
        )


if __name__ == "__main__":
    main()
