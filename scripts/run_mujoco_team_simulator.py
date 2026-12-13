#!/usr/bin/env python3
"""Run the optional MuJoCo two-robot physics and perception experiment."""
import argparse
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from vla_team.mujoco_team_simulator import (
    MujocoConfig, MujocoFault, run_mujoco_team_episode, write_mujoco_episode,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="results/s1-mujoco/episode-0001")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--fault", choices=("none", "local", "shared"), default="none")
    parser.add_argument("--fault-start", type=int, default=20)
    parser.add_argument("--fault-end", type=int, default=40)
    parser.add_argument("--headless", action="store_true",
                        help="skip RGB rendering; uses a geometric camera proxy, not image evidence")
    args = parser.parse_args()
    config = MujocoConfig(max_steps=args.steps, seed=args.seed)
    faults = ()
    if args.fault != "none":
        if args.fault_start >= args.steps:
            parser.error("--fault-start must be smaller than --steps")
        fault_end = min(args.fault_end, args.steps - 1)
        if args.fault == "local":
            faults = (MujocoFault("local_camera_dropout", args.fault_start, fault_end, "robot-1"),)
        else:
            faults = (MujocoFault("shared_camera_dropout", args.fault_start, fault_end),)
    result = run_mujoco_team_episode(config, faults, render=not args.headless)
    write_mujoco_episode(result, args.output)
    unsafe = sum(len(step["unsafe_proximity"]) for step in result["ground_truth"]["steps"])
    print(f"engine=MuJoCo steps={args.steps} rendered_rgb={not args.headless} unsafe_proximity_events={unsafe}")
    print(f"results={args.output}; online.json excludes ground truth")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
