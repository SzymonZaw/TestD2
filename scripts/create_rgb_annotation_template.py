"""Create unlabelled, hash-verified annotation rows from synchronized RGB capture JSONL."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.rgb_detector_calibration import create_annotation_template, load_jsonl


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="one-episode physical capture JSONL")
    parser.add_argument("--frame-root", required=True, help="root directory containing RGB frames")
    parser.add_argument("--robot-ids", required=True, help="comma-separated robot IDs")
    parser.add_argument("--annotator-ids", required=True, help="at least two comma-separated annotator IDs")
    parser.add_argument("--dataset-version", required=True)
    parser.add_argument("--guideline-version", required=True)
    parser.add_argument("--max-skew-ms", type=float, default=50.0)
    parser.add_argument("--output", required=True, help="unlabelled annotation JSONL template")
    args = parser.parse_args()
    robot_ids = tuple(part.strip() for part in args.robot_ids.split(",") if part.strip())
    annotator_ids = tuple(part.strip() for part in args.annotator_ids.split(",") if part.strip())
    if args.max_skew_ms < 0:
        parser.error("--max-skew-ms must be non-negative")
    try:
        rows = create_annotation_template(
            load_jsonl(args.input), robot_ids, args.frame_root,
            dataset_version=args.dataset_version,
            annotation_guideline_version=args.guideline_version,
            annotator_ids=annotator_ids,
            max_timestamp_skew_s=args.max_skew_ms / 1000.0,
        )
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        parser.error(str(exc))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )
    print(f"episode_id={rows[0]['episode_id']} annotation_rows={len(rows)} "
          f"status=UNANNOTATED output={target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
