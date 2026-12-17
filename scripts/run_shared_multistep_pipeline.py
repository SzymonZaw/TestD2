#!/usr/bin/env python3
"""Run the shared multi-step diagnosis/supervision/reconfiguration benchmark."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.shared_episode_pipeline import run_shared_multistep_pipeline


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(range(100, 120)))
    parser.add_argument("--steps", type=int, default=40)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--hazard-period", type=int, default=5)
    parser.add_argument("--goal-progress", type=int, default=12)
    parser.add_argument("--temporal-window", type=int, default=3)
    parser.add_argument("--confirmation-steps", type=int, default=2)
    parser.add_argument("--recovery-steps", type=int, default=3)
    parser.add_argument("--bootstrap-samples", type=int, default=1000)
    parser.add_argument("--cross-channel-common-miss-probability", type=float, default=0.0)
    parser.add_argument("--local-primary-miss-probability", type=float, default=0.0)
    parser.add_argument("--primary-common-miss-probability", type=float, default=0.10)
    parser.add_argument("--communication-dropout-probability", type=float, default=0.0)
    parser.add_argument("--safety-veto-probability", type=float, default=0.0)
    parser.add_argument("--experiment-id", default="shared-multistep-v0.2")
    parser.add_argument("--output", type=Path, default=Path("results/shared-multistep-pipeline-v0.2.json"))
    args = parser.parse_args()
    report = run_shared_multistep_pipeline(
        seeds=tuple(args.seeds),
        steps=args.steps,
        robots=args.robots,
        hazard_period=args.hazard_period,
        goal_progress=args.goal_progress,
        temporal_window=args.temporal_window,
        confirmation_steps=args.confirmation_steps,
        recovery_steps=args.recovery_steps,
        bootstrap_samples=args.bootstrap_samples,
        cross_channel_common_miss_probability=args.cross_channel_common_miss_probability,
        local_primary_miss_probability=args.local_primary_miss_probability,
        noise_parameters={"primary_common_miss_probability": args.primary_common_miss_probability},
        communication_dropout_probability=args.communication_dropout_probability,
        safety_veto_probability=args.safety_veto_probability,
        experiment_id=args.experiment_id,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "episodes": len(report["episodes"]),
        "steps_per_episode": report["manifest"]["steps_per_episode"],
        "policies": report["manifest"]["policies"],
        "schema_version": report["schema_version"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
