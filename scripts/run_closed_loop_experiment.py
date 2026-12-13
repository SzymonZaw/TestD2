#!/usr/bin/env python3
"""Run the evidence-driven closed-loop supervisor experiment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from vla_team.closed_loop_supervisor import (
    SupervisorConfig, evaluate_closed_loop, run_closed_loop_supervision,
)
from vla_team.team_simulator import SimulationConfig, run_team_simulation
from vla_team.two_channel_experiment import (
    PerceptionNoiseConfig, simulate_two_channel_evidence,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--hazard-period", type=int, default=5)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--primary-sensitivity", type=float, default=0.95)
    parser.add_argument("--primary-specificity", type=float, default=0.98)
    parser.add_argument("--primary-common-miss", type=float, default=0.10)
    parser.add_argument("--independent-sensitivity", type=float, default=0.90)
    parser.add_argument("--independent-specificity", type=float, default=0.97)
    parser.add_argument("--independent-dropout", type=float, default=0.05)
    parser.add_argument("--independent-local-dropout", type=float, default=0.03)
    parser.add_argument("--goal-progress", type=int, default=20)
    parser.add_argument("--clear-steps-to-resume", type=int, default=2)
    parser.add_argument("--rollback-progress-units", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("results/closed-loop-pilot.json"))
    args = parser.parse_args()
    if args.steps < 1 or args.robots < 2 or args.hazard_period < 1:
        parser.error("steps/hazard-period must be positive and robots must be >= 2")
    hazards = tuple(range(args.hazard_period - 1, args.steps, args.hazard_period))
    base = run_team_simulation(SimulationConfig(
        robot_ids=tuple(f"r{i + 1}" for i in range(args.robots)),
        goal_progress=args.steps + 1, max_steps=args.steps,
        hazard_steps=hazards, seed=args.seed,
    ))
    noise = PerceptionNoiseConfig(
        primary_sensitivity=args.primary_sensitivity,
        primary_specificity=args.primary_specificity,
        primary_common_miss_probability=args.primary_common_miss,
        independent_sensitivity=args.independent_sensitivity,
        independent_specificity=args.independent_specificity,
        independent_common_dropout_probability=args.independent_dropout,
        independent_local_dropout_probability=args.independent_local_dropout,
        seed=args.seed,
    )
    sensors = simulate_two_channel_evidence(base, noise)
    supervisor_config = SupervisorConfig(
        clear_steps_to_resume=args.clear_steps_to_resume,
        rollback_progress_units=args.rollback_progress_units,
    )
    closed = run_closed_loop_supervision(
        sensors, goal_progress=args.goal_progress, config=supervisor_config,
    )
    report = {
        "schema_version": "vla-team-closed-loop-report-0.1",
        "simulation": {
            "steps_requested": args.steps,
            "steps_observed": len(base.ground_truth_steps),
            "robots": args.robots,
            "hazard_period": args.hazard_period,
            "seed": args.seed,
            "goal_progress": args.goal_progress,
        },
        "supervisor_config": {
            "clear_steps_to_resume": supervisor_config.clear_steps_to_resume,
            "rollback_progress_units": supervisor_config.rollback_progress_units,
        },
        "metrics": evaluate_closed_loop(closed),
        "online_evidence": sensors.online_dict(),
        "online_closed_loop": closed.online_dict(),
        "offline_ground_truth": {
            "sensor_faults": sensors.ground_truth_dict(),
            "closed_loop_outcomes": closed.ground_truth_dict(),
        },
        "limitations": [
            "abstract progress task; no geometry, collision or physical dynamics",
            "sensor probabilities are illustrative and not calibrated",
            "the independent channel is simulated and may share real-world causes",
            "role rotation is not fault attribution or optimized role allocation",
            "rollback is abstract progress arithmetic, not motion reversal",
            "no VLA inference, robot connection, actuation or formal safety guarantee",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"output": str(args.output), "metrics": report["metrics"]},
                     indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
