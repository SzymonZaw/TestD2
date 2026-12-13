#!/usr/bin/env python3
"""Run a factorial sensitivity grid for paired supervisor ablations."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from vla_team.paired_supervisor_sensitivity import run_paired_supervisor_sensitivity


def _probabilities(value: str) -> tuple[float, ...]:
    try:
        values = tuple(float(part.strip()) for part in value.split(",") if part.strip())
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected comma-separated probabilities") from exc
    if not values:
        raise argparse.ArgumentTypeError("at least one probability is required")
    if any(not 0.0 <= item <= 1.0 for item in values):
        raise argparse.ArgumentTypeError("probabilities must be in [0, 1]")
    return values


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-start", type=int, default=100)
    parser.add_argument("--seed-count", type=int, default=50)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--hazard-period", type=int, default=5)
    parser.add_argument("--goal-progress", type=int, default=20)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--common-miss-grid", type=_probabilities, default=(0.0, 0.1, 0.3, 0.5))
    parser.add_argument("--independent-dropout-grid", type=_probabilities, default=(0.0, 0.05, 0.2, 0.4))
    parser.add_argument("--output", type=Path, default=Path("results/paired-supervisor-sensitivity.json"))
    args = parser.parse_args()
    if args.seed_start < 0 or args.seed_count < 2:
        parser.error("seed-start must be >= 0 and seed-count must be >= 2")
    if args.steps < 1 or args.robots < 2 or args.hazard_period < 1:
        parser.error("steps/hazard-period must be positive and robots must be >= 2")
    if args.goal_progress < 1 or args.bootstrap_samples < 100:
        parser.error("goal-progress must be positive and bootstrap-samples >= 100")

    report = run_paired_supervisor_sensitivity(
        seeds=tuple(range(args.seed_start, args.seed_start + args.seed_count)),
        common_miss_probabilities=args.common_miss_grid,
        independent_dropout_probabilities=args.independent_dropout_grid,
        steps=args.steps, robots=args.robots, hazard_period=args.hazard_period,
        goal_progress=args.goal_progress, bootstrap_samples=args.bootstrap_samples,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "design": report["design"],
        "scenario_count": len(report["scenarios"]),
    }, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
