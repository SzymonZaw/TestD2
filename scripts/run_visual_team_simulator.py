#!/usr/bin/env python3
"""Run the lightweight S1 visual multi-robot simulator."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from vla_team.visual_team_simulator import VisualConfig, VisualFault, run_visual_episode, write_visual_episode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="results/s1-visual/episode-0001")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--fault", choices=("none", "local", "shared"), default="shared")
    parser.add_argument("--fault-start", type=int, default=5)
    parser.add_argument("--fault-end", type=int, default=12)
    args = parser.parse_args()
    config = VisualConfig(seed=args.seed, max_steps=args.steps)
    faults = ()
    if args.fault == "local":
        faults = (VisualFault("local_occlusion", args.fault_start, args.fault_end, "robot-1"),)
    elif args.fault == "shared":
        faults = (VisualFault("shared_occlusion", args.fault_start, args.fault_end),)
    result = run_visual_episode(config, faults)
    write_visual_episode(result, args.output)
    unsafe = sum(len(step["unsafe_attempts"]) for step in result["ground_truth"]["steps"])
    print(f"output={args.output} steps={args.steps} frames={len(result['frames'])} unsafe_attempts={unsafe}")
    print("online ground_truth_included=False; inspect ground_truth.json only during offline evaluation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
