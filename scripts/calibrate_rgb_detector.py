"""Calibrate the red-marker pixel detector on episode-disjoint annotations."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.rgb_detector_calibration import (
    calibrate_red_marker_detector,
    load_json,
    load_jsonl,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", required=True, help="adjudicated annotation JSONL")
    parser.add_argument("--split", required=True, help="episode-disjoint split manifest JSON")
    parser.add_argument("--frame-root", required=True, help="root directory containing annotated RGB frames")
    parser.add_argument("--output", required=True, help="calibration report JSON")
    parser.add_argument("--channel-tolerance", type=int, default=45)
    parser.add_argument("--max-fpr", type=float, default=None,
                        help="optional maximum false-positive rate on calibration episodes")
    parser.add_argument("--max-skew-ms", type=float, default=50.0,
                        help="maximum timestamp skew among annotated frames at the same episode step")
    args = parser.parse_args()
    if not 0 <= args.channel_tolerance <= 255:
        parser.error("--channel-tolerance must be in [0,255]")
    if args.max_fpr is not None and not 0 <= args.max_fpr <= 1:
        parser.error("--max-fpr must be in [0,1]")
    if args.max_skew_ms < 0:
        parser.error("--max-skew-ms must be non-negative")
    try:
        report = calibrate_red_marker_detector(
            load_jsonl(args.annotations),
            load_json(args.split),
            args.frame_root,
            channel_tolerance=args.channel_tolerance,
            max_fpr=args.max_fpr,
            max_timestamp_skew_s=args.max_skew_ms / 1000.0,
        )
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        parser.error(str(exc))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(
        f"threshold={report['selected_threshold']:.8f} "
        f"calibration_f1={report['calibration_metrics']['f1']:.4f} "
        f"test_f1={report['held_out_test_metrics']['f1']:.4f} "
        f"test_fpr={report['held_out_test_metrics']['false_positive_rate']:.4f} "
        f"report={target}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
