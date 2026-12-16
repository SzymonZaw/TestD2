"""CLI for the shared diagnosis benchmark."""
from __future__ import annotations

import argparse

from vla_team.shared_diagnosis_benchmark import run_shared_benchmark, write_benchmark_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run paired S0-S9 diagnosis benchmark.")
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--credible-mass", type=float, default=0.95)
    parser.add_argument("--output", default="reports/shared-diagnosis-benchmark.json")
    args = parser.parse_args()
    report = run_shared_benchmark(
        episodes=args.episodes, seed=args.seed, credible_mass=args.credible_mass
    )
    write_benchmark_report(report, args.output)
    print(f"wrote {args.output}")
    print(f"completed={len(report['completed_scenarios'])} skipped={len(report['skipped_scenarios'])}")


if __name__ == "__main__":
    main()
