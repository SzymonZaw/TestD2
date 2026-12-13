#!/usr/bin/env python3
"""Run the reproducible two-channel perception experiment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from vla_team.team_simulator import SimulationConfig, run_team_simulation
from vla_team.two_channel_experiment import (
    PerceptionNoiseConfig,
    evaluate_two_channel_experiment,
    simulate_two_channel_evidence,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes-steps", type=int, default=100)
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
    parser.add_argument("--temporal-window", type=int, default=3)
    parser.add_argument("--output", type=Path, default=Path("results/two-channel-pilot.json"))
    args = parser.parse_args()

    if args.episodes_steps < 1 or args.robots < 2 or args.hazard_period < 1:
        parser.error("steps/hazard-period must be positive and robots must be >= 2")
    hazards = tuple(range(args.hazard_period - 1, args.episodes_steps, args.hazard_period))
    # goal_progress is deliberately unreachable within the requested horizon,
    # so the simulator emits the complete fixed observation horizon.
    sim_config = SimulationConfig(
        robot_ids=tuple(f"r{i + 1}" for i in range(args.robots)),
        goal_progress=args.episodes_steps + 1,
        max_steps=args.episodes_steps,
        hazard_steps=hazards,
        seed=args.seed,
    )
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
    base_trace = run_team_simulation(sim_config)
    sensor_trace = simulate_two_channel_evidence(base_trace, noise)
    report = {
        "schema_version": "vla-team-two-channel-report-0.1",
        "simulation": {
            "steps_requested": args.episodes_steps,
            "steps_observed": len(base_trace.online_steps),
            "robots": args.robots,
            "hazard_period": args.hazard_period,
            "seed": args.seed,
        },
        "noise_config": {
            "primary_sensitivity": noise.primary_sensitivity,
            "primary_specificity": noise.primary_specificity,
            "primary_common_miss_probability": noise.primary_common_miss_probability,
            "independent_sensitivity": noise.independent_sensitivity,
            "independent_specificity": noise.independent_specificity,
            "independent_common_dropout_probability": noise.independent_common_dropout_probability,
            "independent_local_dropout_probability": noise.independent_local_dropout_probability,
            "seed": noise.seed,
        },
        "metrics": evaluate_two_channel_experiment(
            sensor_trace, temporal_window=args.temporal_window,
        ),
        "online_evidence": sensor_trace.online_dict(),
        "offline_ground_truth": sensor_trace.ground_truth_dict(),
        "limitations": [
            "abstract discrete-time task; no spatial geometry or physical dynamics",
            "probability parameters are illustrative until empirically calibrated",
            "independent cue is a separate simulated channel, not a real sensor",
            "binary baseline scores are not causal diagnosis",
            "no VLA inference, robot connection, actuation or safety claim",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
                            encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "steps": len(base_trace.online_steps),
        "metrics": report["metrics"],
    }, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
