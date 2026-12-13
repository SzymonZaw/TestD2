#!/usr/bin/env python3
"""Run paired supervisor policies under correlated cross-channel false clears."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.uncertainty_supervisor_experiment import run_uncertainty_supervisor_experiment


def _probabilities(raw: str, name: str) -> tuple[float, ...]:
    try:
        values = tuple(float(part) for part in raw.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"{name} must be comma-separated probabilities") from None
    if not values or any(not 0.0 <= value <= 1.0 for value in values):
        raise argparse.ArgumentTypeError(f"{name} values must be in [0, 1]")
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
    parser.add_argument("--shared-cause-grid", default="0,0.05,0.2,0.4")
    parser.add_argument("--independent-dropout-grid", default="0,0.05,0.2,0.4")
    parser.add_argument("--output", type=Path, default=Path("results/correlated-channel-supervisor-grid.json"))
    args = parser.parse_args()
    if args.seed_start < 0 or args.seed_count < 1:
        parser.error("seed-start must be >= 0 and seed-count >= 1")
    if args.steps < 1 or args.robots < 2 or args.hazard_period < 1 or args.goal_progress < 1:
        parser.error("steps/hazard-period/goal-progress must be positive and robots >= 2")
    if args.bootstrap_samples < 100:
        parser.error("bootstrap-samples must be >= 100")
    shared_values = _probabilities(args.shared_cause_grid, "shared-cause-grid")
    dropout_values = _probabilities(args.independent_dropout_grid, "independent-dropout-grid")

    seeds = tuple(range(args.seed_start, args.seed_start + args.seed_count))
    scenarios = []
    for shared_probability in shared_values:
        for dropout in dropout_values:
            report = run_uncertainty_supervisor_experiment(
                seeds=seeds,
                steps=args.steps,
                robots=args.robots,
                hazard_period=args.hazard_period,
                goal_progress=args.goal_progress,
                bootstrap_samples=args.bootstrap_samples,
                noise_parameters={"independent_common_dropout_probability": dropout},
                cross_channel_common_miss_probability=shared_probability,
            )
            scenarios.append({
                "cross_channel_common_miss_probability": shared_probability,
                "independent_common_dropout_probability": dropout,
                "report": report,
            })
            print(
                f"Completed shared_cause={shared_probability:g}, "
                f"independent_dropout={dropout:g}",
                flush=True,
            )

    output = {
        "schema_version": "vla-team-correlated-channel-supervisor-grid-0.1",
        "design": {
            "independent_unit": "seed",
            "seed_start": args.seed_start,
            "seed_count": args.seed_count,
            "steps": args.steps,
            "robots": args.robots,
            "hazard_period": args.hazard_period,
            "goal_progress": args.goal_progress,
            "bootstrap_samples": args.bootstrap_samples,
            "bootstrap_unit": "whole_seed",
            "shared_cause_grid": list(shared_values),
            "independent_dropout_grid": list(dropout_values),
            "scenario_count": len(scenarios),
        },
        "scenarios": scenarios,
        "limitations": [
            "abstract discrete progress simulator; no geometry, dynamics, physical robots or VLA inference",
            "shared cause is a synthetic hazard-conditioned event that forces both channels to false-clear",
            "shared-cause probabilities are stress-test parameters, not empirically calibrated fault rates",
            "a shared false-clear and a nominal clear scene have the same online signature in this model",
            "ground truth and latent shared-cause labels are used only for offline evaluation",
            "zero unsafe attempts is not evidence of physical safety; report safety and task progress together",
            "whole-seed bootstrap intervals are exploratory and no multiplicity correction is applied",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "scenario_count": len(scenarios),
        "seed_count_per_scenario": args.seed_count,
        "policies": list(scenarios[0]["report"]["summary"]),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
