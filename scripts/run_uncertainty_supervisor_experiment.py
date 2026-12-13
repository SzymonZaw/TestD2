#!/usr/bin/env python3
"""Run paired uncertainty-aware supervisor policies."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.uncertainty_supervisor_experiment import run_uncertainty_supervisor_experiment


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-start", type=int, default=100)
    parser.add_argument("--seed-count", type=int, default=50)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--hazard-period", type=int, default=5)
    parser.add_argument("--goal-progress", type=int, default=20)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--independent-dropout-grid", default="0,0.05,0.2,0.4")
    parser.add_argument("--output", type=Path, default=Path("results/uncertainty-supervisor-pilot.json"))
    args = parser.parse_args()
    if args.seed_start < 0 or args.seed_count < 1:
        parser.error("seed-start must be >= 0 and seed-count >= 1")
    if args.steps < 1 or args.robots < 2 or args.hazard_period < 1 or args.goal_progress < 1:
        parser.error("steps/hazard-period/goal-progress must be positive and robots >= 2")
    if args.bootstrap_samples < 100:
        parser.error("bootstrap-samples must be >= 100")
    try:
        dropout_values = tuple(float(value) for value in args.independent_dropout_grid.split(","))
    except ValueError:
        parser.error("independent-dropout-grid must be comma-separated probabilities")
    if not dropout_values or any(not 0 <= value <= 1 for value in dropout_values):
        parser.error("independent-dropout-grid values must be in [0, 1]")

    reports = []
    for index, dropout in enumerate(dropout_values):
        report = run_uncertainty_supervisor_experiment(
            seeds=tuple(range(args.seed_start, args.seed_start + args.seed_count)),
            steps=args.steps, robots=args.robots, hazard_period=args.hazard_period,
            goal_progress=args.goal_progress, bootstrap_samples=args.bootstrap_samples,
            noise_parameters={"independent_common_dropout_probability": dropout},
        )
        reports.append({"independent_common_dropout_probability": dropout, "report": report})
        print(f"Completed dropout={dropout:g}", flush=True)
    output = {
        "schema_version": "vla-team-uncertainty-supervisor-dropout-grid-0.1",
        "design": {"dropout_values": list(dropout_values), "seed_start": args.seed_start,
                   "seed_count": args.seed_count, "steps": args.steps, "robots": args.robots,
                   "hazard_period": args.hazard_period, "goal_progress": args.goal_progress,
                   "bootstrap_samples": args.bootstrap_samples},
        "scenarios": reports,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "scenario_count": len(reports),
                      "policies": list(reports[0]["report"]["summary"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
