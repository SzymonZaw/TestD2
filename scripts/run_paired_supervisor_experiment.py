#!/usr/bin/env python3
"""Run paired multi-seed ablations of the team supervisor."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

# When executed as a script, Python puts scripts/ (not the repository root)
# on sys.path. Add the project root so vla_team is importable from any cwd.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from vla_team.paired_supervisor_experiment import run_paired_supervisor_experiment


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-start", type=int, default=100)
    parser.add_argument("--seed-count", type=int, default=20)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--hazard-period", type=int, default=5)
    parser.add_argument("--goal-progress", type=int, default=20)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--output", type=Path, default=Path("results/paired-supervisor-pilot.json"))
    parser.add_argument("--primary-sensitivity", type=float, default=0.95)
    parser.add_argument("--primary-specificity", type=float, default=0.98)
    parser.add_argument("--primary-common-miss", type=float, default=0.10)
    parser.add_argument("--independent-sensitivity", type=float, default=0.90)
    parser.add_argument("--independent-specificity", type=float, default=0.97)
    parser.add_argument("--independent-dropout", type=float, default=0.05)
    parser.add_argument("--independent-local-dropout", type=float, default=0.03)
    args = parser.parse_args()
    if args.seed_start < 0 or args.seed_count < 1:
        parser.error("seed-start must be >= 0 and seed-count must be >= 1")
    if args.steps < 1 or args.robots < 2 or args.hazard_period < 1:
        parser.error("steps/hazard-period must be positive and robots must be >= 2")
    if args.goal_progress < 1 or args.bootstrap_samples < 100:
        parser.error("goal-progress must be positive and bootstrap-samples >= 100")

    report = run_paired_supervisor_experiment(
        seeds=tuple(range(args.seed_start, args.seed_start + args.seed_count)),
        steps=args.steps,
        robots=args.robots,
        hazard_period=args.hazard_period,
        goal_progress=args.goal_progress,
        bootstrap_samples=args.bootstrap_samples,
        noise_parameters={
            "primary_sensitivity": args.primary_sensitivity,
            "primary_specificity": args.primary_specificity,
            "primary_common_miss_probability": args.primary_common_miss,
            "independent_sensitivity": args.independent_sensitivity,
            "independent_specificity": args.independent_specificity,
            "independent_common_dropout_probability": args.independent_dropout,
            "independent_local_dropout_probability": args.independent_local_dropout,
        },
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "seed_count": report["design"]["seed_count"],
        "summary": report["summary"],
        "all_pairwise_paired_differences": report["all_pairwise_paired_differences"],
    }, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
