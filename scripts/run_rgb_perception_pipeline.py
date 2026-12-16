"""Run the RGB-frame detector, temporal feature extraction and team diagnosis."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from vla_team.rgb_perception_pipeline import (
    CAPTURE_SCHEMA_VERSION,
    RedMarkerDetector,
    run_rgb_perception_pipeline,
)


def load_jsonl(path: str) -> list[dict]:
    records = []
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: record must be an object")
            records.append(value)
    if not records:
        raise ValueError("input JSONL contains no records")
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="capture JSONL referencing physical RGB files and independent sensor samples")
    parser.add_argument("--frame-root", required=True, help="root directory containing RGB frame files")
    parser.add_argument("--output", required=True, help="JSON pipeline result")
    parser.add_argument("--robot-ids", required=True, help="comma-separated robot IDs")
    parser.add_argument("--red-fraction-threshold", type=float, default=0.01,
                        help="fixed minimum fraction of red-marker pixels for a positive detection")
    parser.add_argument("--red-channel-tolerance", type=int, default=45)
    parser.add_argument("--max-skew-ms", type=float, default=50.0)
    parser.add_argument("--persistence-steps", type=int, default=3)
    args = parser.parse_args()
    robot_ids = tuple(part.strip() for part in args.robot_ids.split(",") if part.strip())
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        parser.error("--robot-ids must contain at least two unique IDs")
    if args.max_skew_ms < 0 or args.persistence_steps < 1:
        parser.error("--max-skew-ms must be non-negative and --persistence-steps positive")
    detector = RedMarkerDetector(
        channel_tolerance=args.red_channel_tolerance,
        minimum_fraction=args.red_fraction_threshold,
    )
    result = run_rgb_perception_pipeline(
        load_jsonl(args.input), robot_ids, args.frame_root,
        detector=detector, max_timestamp_skew_s=args.max_skew_ms / 1000.0,
        minimum_persistent_steps=args.persistence_steps,
    )
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(f"episode_id={result['episode_id']} records={result['diagnosis']['input_records']} "
          f"detector={result['detector']['detector_id']} output={target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
