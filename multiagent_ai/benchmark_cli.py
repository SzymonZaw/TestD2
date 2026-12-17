"""Installed console entry point for the synthetic provenance benchmark."""
from __future__ import annotations

import argparse

from .benchmark import run_benchmark, write_report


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


if __name__ == "__main__":
    main()
