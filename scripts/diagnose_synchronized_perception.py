"""Diagnose paired physical camera detections against independent sensor cues."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from vla_team.synchronized_perception import (
    diagnose_synchronized_records,
    load_synchronized_jsonl,
    verify_frame_references,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSONL synchronized physical sensor records")
    parser.add_argument("--output", required=True, help="JSON output path for online diagnosis")
    parser.add_argument("--frame-root", required=True, help="root directory containing the captured RGB frame files")
    parser.add_argument("--robot-ids", required=True,
                        help="comma-separated robot IDs; must match every record")
    parser.add_argument("--max-skew-ms", type=float, default=50.0,
                        help="maximum allowed skew across camera, independent sensor and robot timestamps")
    parser.add_argument("--persistence-steps", type=int, default=3,
                        help="consecutive observations required to identify a local camera miss")
    args = parser.parse_args()
    robot_ids = tuple(part.strip() for part in args.robot_ids.split(",") if part.strip())
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        parser.error("--robot-ids must contain at least two unique IDs")
    if args.max_skew_ms < 0:
        parser.error("--max-skew-ms must be non-negative")
    if args.persistence_steps < 1:
        parser.error("--persistence-steps must be positive")

    records = load_synchronized_jsonl(args.input)
    frame_verification = verify_frame_references(records, args.frame_root)
    result = diagnose_synchronized_records(
        records, robot_ids,
        max_timestamp_skew_s=args.max_skew_ms / 1000.0,
        minimum_persistent_steps=args.persistence_steps,
    )
    result["frame_verification"] = frame_verification
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
                      encoding="utf-8")
    localized = sum(
        item["diagnosis_status"] == "identified" and bool(item["candidate_faulty_robots"])
        for item in result["diagnoses"]
    )
    print(f"episode_id={result['episode_id']} records={result['input_records']} "
          f"localized_steps={localized} output={target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
