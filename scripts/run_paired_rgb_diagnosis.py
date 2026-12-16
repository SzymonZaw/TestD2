"""Run timestamp-aligned RGB anomaly diagnosis on paired robot recordings."""
from __future__ import annotations

import argparse
import json

from vla_team.paired_rgb_diagnosis import run_paired_rgb_analysis


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--training-jsonl", required=True,
                        help="nominal RGB frame manifest; at least two episodes per robot")
    parser.add_argument("--calibration-jsonl", required=True,
                        help="separate nominal calibration RGB frame manifest")
    parser.add_argument("--evaluation-jsonl", required=True,
                        help="held-out paired RGB frame manifest")
    parser.add_argument("--robot-ids", required=True,
                        help="comma-separated exact robot IDs, e.g. robot-a,robot-b")
    parser.add_argument("--output-jsonl", required=True)
    parser.add_argument("--target-fpr", type=float, default=0.05)
    parser.add_argument("--grid-size", type=int, default=4)
    parser.add_argument("--max-skew-ms", type=float, default=50.0)
    parser.add_argument("--persistence-steps", type=int, default=3)
    args = parser.parse_args(argv)
    robot_ids = tuple(item.strip() for item in args.robot_ids.split(",") if item.strip())
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        parser.error("--robot-ids must contain at least two distinct IDs")
    if args.max_skew_ms < 0:
        parser.error("--max-skew-ms must be non-negative")
    try:
        result = run_paired_rgb_analysis(
            training_jsonl=args.training_jsonl,
            calibration_jsonl=args.calibration_jsonl,
            evaluation_jsonl=args.evaluation_jsonl,
            robot_ids=robot_ids,
            output_jsonl=args.output_jsonl,
            target_fpr=args.target_fpr,
            grid_size=args.grid_size,
            max_skew_seconds=args.max_skew_ms / 1000.0,
            persistence_steps=args.persistence_steps,
        )
    except (OSError, TypeError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
