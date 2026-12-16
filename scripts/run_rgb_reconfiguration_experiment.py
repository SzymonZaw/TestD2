"""Run the controlled RGB -> diagnosis -> role-allocation replay experiment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.rgb_perception_pipeline import RedMarkerDetector
from vla_team.rgb_reconfiguration_experiment import run_rgb_reconfiguration_experiment


def _load_jsonl(path: str) -> list[dict]:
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
        raise ValueError("input capture JSONL is empty")
    return records


def _load_constraints(path: str, robot_ids: tuple[str, ...]):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("constraints JSON must be an object keyed by zero-based step")
    expected_edges = {
        (sender, recipient) for sender in robot_ids
        for recipient in robot_ids if sender != recipient
    }
    communications, safety = {}, {}
    for key, item in raw.items():
        try:
            step = int(key)
        except (TypeError, ValueError) as exc:
            raise ValueError("constraint keys must be integer step indices") from exc
        if str(step) != str(key) or step < 0 or not isinstance(item, dict):
            raise ValueError("constraint keys must be canonical non-negative step strings")
        if set(item) != {"communication_availability", "safety_approved"}:
            raise ValueError(f"step {step} must define communication_availability and safety_approved")
        edges = item["communication_availability"]
        if not isinstance(edges, list):
            raise ValueError(f"step {step}: communication_availability must be a list")
        links = {}
        for edge in edges:
            if not isinstance(edge, dict) or set(edge) != {"sender", "recipient", "available"}:
                raise ValueError(f"step {step}: each communication edge needs sender, recipient, available")
            pair = (edge["sender"], edge["recipient"])
            if pair in links or pair not in expected_edges or type(edge["available"]) is not bool:
                raise ValueError(f"step {step}: invalid, duplicate or unknown directed communication edge")
            links[pair] = edge["available"]
        if set(links) != expected_edges:
            raise ValueError(f"step {step}: every directed team link must be provided")
        approvals = item["safety_approved"]
        if (not isinstance(approvals, dict) or set(approvals) != set(robot_ids)
                or any(type(value) is not bool for value in approvals.values())):
            raise ValueError(f"step {step}: safety_approved must provide a bool for every robot")
        communications[step] = links
        safety[step] = approvals
    return communications, safety


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="physical-format RGB capture JSONL")
    parser.add_argument("--frame-root", required=True, help="root directory for referenced RGB images")
    parser.add_argument("--constraints", required=True, help="JSON file with per-step communication and safety inputs")
    parser.add_argument("--robot-ids", required=True, help="comma-separated robot IDs")
    parser.add_argument("--output", required=True, help="output JSON path")
    parser.add_argument("--red-fraction-threshold", type=float, default=0.01)
    parser.add_argument("--red-channel-tolerance", type=int, default=45)
    parser.add_argument("--max-skew-ms", type=float, default=50.0)
    parser.add_argument("--persistence-steps", type=int, default=3)
    parser.add_argument("--confirmation-steps", type=int, default=2)
    parser.add_argument("--recovery-steps", type=int, default=3)
    args = parser.parse_args()
    robot_ids = tuple(part.strip() for part in args.robot_ids.split(",") if part.strip())
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        parser.error("--robot-ids must contain at least two unique IDs")
    if args.max_skew_ms < 0 or min(args.persistence_steps, args.confirmation_steps, args.recovery_steps) < 1:
        parser.error("skew must be non-negative and step counts positive")
    try:
        communication, safety = _load_constraints(args.constraints, robot_ids)
        result = run_rgb_reconfiguration_experiment(
            _load_jsonl(args.input), robot_ids, args.frame_root,
            communication_availability_by_step=communication,
            safety_approved_by_step=safety,
            detector=RedMarkerDetector(
                channel_tolerance=args.red_channel_tolerance,
                minimum_fraction=args.red_fraction_threshold,
            ),
            max_timestamp_skew_s=args.max_skew_ms / 1000.0,
            minimum_persistent_steps=args.persistence_steps,
            confirmation_steps=args.confirmation_steps,
            recovery_steps=args.recovery_steps,
        )
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(f"episode_id={result['episode_id']} steps={result['input_records']} "
          f"execution={result['execution_status']} output={target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
