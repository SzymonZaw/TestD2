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
    parser.add_argument("--red-fraction-threshold", type=float, default=None,
                        help="override the fixed pixel-fraction threshold (not allowed with a calibration report)")
    parser.add_argument("--red-channel-tolerance", type=int, default=None)
    parser.add_argument("--calibration-report", default=None,
                        help="use the frozen threshold and detector settings from calibrate_rgb_detector.py")
    parser.add_argument("--max-skew-ms", type=float, default=50.0)
    parser.add_argument("--persistence-steps", type=int, default=3)
    args = parser.parse_args()
    robot_ids = tuple(part.strip() for part in args.robot_ids.split(",") if part.strip())
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        parser.error("--robot-ids must contain at least two unique IDs")
    if args.max_skew_ms < 0 or args.persistence_steps < 1:
        parser.error("--max-skew-ms must be non-negative and --persistence-steps positive")
    calibration_id = None
    if args.calibration_report:
        try:
            calibration = json.loads(Path(args.calibration_report).read_text(encoding="utf-8"))
            if not isinstance(calibration, dict) or calibration.get("schema_version") != "vla-team-rgb-detector-calibration-0.1":
                raise ValueError("unsupported calibration report schema")
            detector_config = calibration["detector"]
            threshold = calibration["selected_threshold"]
            tolerance = detector_config["channel_tolerance"]
            calibration_id = calibration["calibration_id"]
            if detector_config.get("detector_id") != "rgb_red_marker_fraction_v0.1":
                raise ValueError("calibration report is for a different detector")
            if (isinstance(threshold, bool) or not isinstance(threshold, (int, float))
                    or not 0 <= threshold <= 1):
                raise ValueError("calibration report threshold must be in [0,1]")
            if isinstance(tolerance, bool) or not isinstance(tolerance, int) or not 0 <= tolerance <= 255:
                raise ValueError("calibration report channel_tolerance must be in [0,255]")
            if not isinstance(calibration_id, str) or not calibration_id.startswith("sha256:"):
                raise ValueError("calibration report has no valid calibration_id")
            if args.red_fraction_threshold is not None and args.red_fraction_threshold != threshold:
                raise ValueError("do not override the threshold when --calibration-report is supplied")
            if args.red_channel_tolerance is not None and args.red_channel_tolerance != tolerance:
                raise ValueError("--red-channel-tolerance conflicts with calibration report")
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            parser.error(f"invalid calibration report: {exc}")
    else:
        threshold = 0.01 if args.red_fraction_threshold is None else args.red_fraction_threshold
        tolerance = 45 if args.red_channel_tolerance is None else args.red_channel_tolerance
    detector = RedMarkerDetector(
        channel_tolerance=tolerance,
        minimum_fraction=threshold,
        calibration_id=calibration_id,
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
