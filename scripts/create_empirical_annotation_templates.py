"""Create unverified episode-level annotation templates from paired trace JSONL.

This creates blanks only. It never labels a perception/action/execution error.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


ERROR_TYPES = ("perception", "action", "execution")


def load_paired_traces(path: str):
    groups = defaultdict(list)
    with open(path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
            pairing = row.get("pairing")
            if not isinstance(pairing, dict) or pairing.get("pairing_type") != "offline_paired_recordings":
                raise ValueError(f"{path}:{line_no}: not a paired offline inference trace")
            required = ("pair_episode_id", "cluster_id", "condition", "robot_id", "paired_trace_id")
            if any(not isinstance(pairing.get(key), str) or not pairing[key].strip() for key in required):
                raise ValueError(f"{path}:{line_no}: incomplete pairing metadata")
            groups[pairing["pair_episode_id"]].append(row)
    if not groups:
        raise ValueError("no paired trace records found")
    return groups


def build_templates(groups):
    if not isinstance(groups, dict):
        normalized = defaultdict(list)
        for row in groups:
            pairing = row.get("pairing", {})
            normalized[pairing.get("pair_episode_id")].append(row)
        groups = normalized
    output = []
    for pair_episode_id, rows in sorted(groups.items()):
        robot_ids = sorted({row["pairing"]["robot_id"] for row in rows})
        if len(robot_ids) != 2:
            raise ValueError(f"{pair_episode_id}: expected exactly two robot IDs, got {robot_ids}")
        conditions = {row["pairing"]["condition"] for row in rows}
        clusters = {row["pairing"]["cluster_id"] for row in rows}
        tasks = {row["dataset"]["instruction"] for row in rows}
        if len(conditions) != 1 or len(clusters) != 1 or len(tasks) != 1:
            raise ValueError(f"{pair_episode_id}: inconsistent condition, cluster, or task across trace rows")
        models, checkpoints, refs = {}, {}, {}
        for robot_id in robot_ids:
            agent_rows = [r for r in rows if r["pairing"]["robot_id"] == robot_id]
            models[robot_id] = agent_rows[0]["model"]["model_id"]
            checkpoints[robot_id] = agent_rows[0]["model"]["checkpoint"]
            refs[robot_id] = [r["pairing"]["paired_trace_id"] for r in agent_rows]
        annotations = {}
        for robot_id in robot_ids:
            annotations[robot_id] = {"errors": {
                error_type: {
                    "value": None,
                    "ground_truth_source": "pending_independent_ground_truth",
                    "labeler": "pending_annotation",
                    "verification_status": "unverified",
                } for error_type in ERROR_TYPES
            }}
        output.append({
            "schema_version": "vla-team-empirical-episode-0.1",
            "episode_id": pair_episode_id,
            "cluster_id": next(iter(clusters)),
            "condition": next(iter(conditions)),
            "task_id": next(iter(tasks)),
            "execution_mode": "offline_inference",
            "model_id": "paired-models-see-robot_model_ids",
            "checkpoint_revision": None,
            "robot_model_ids": models,
            "robot_checkpoints": checkpoints,
            "trace_refs": refs,
            "robots": annotations,
        })
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="paired SmolVLA inference trace JSONL")
    parser.add_argument("--output", required=True, help="unverified annotation-template JSONL")
    args = parser.parse_args(argv)
    templates = build_templates(load_paired_traces(args.input))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        for row in templates:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n")
    print(f"Created {len(templates)} UNVERIFIED annotation templates at {target}; no labels were inferred.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
