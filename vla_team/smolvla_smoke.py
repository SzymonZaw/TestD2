"""Opt-in offline SmolVLA inference against a real LeRobot dataset frame.

This command downloads/loads model and dataset as needed. It never connects to
or commands a physical robot. The frame is checked against checkpoint features.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import time
from collections.abc import Mapping
from pathlib import Path
from importlib.metadata import PackageNotFoundError, version

from .trace_store import append_trace_jsonl, build_smolvla_trace_record

from .smolvla_adapter import LeRobotSmolVLAAdapter
from .vla_interface import VLAObservation


def observation_from_lerobot_frame(frame, episode_id: str, robot_id: str, step_index: int):
    if not isinstance(frame, Mapping):
        frame = dict(frame)
    task = frame.get("task")
    if isinstance(task, (list, tuple)) and len(task) == 1:
        task = task[0]
    if not isinstance(task, str) or not task.strip():
        raise ValueError("LeRobot frame must contain a non-empty task string")
    return VLAObservation(
        episode_id=episode_id, robot_id=robot_id, step_index=step_index,
        instruction=task, observation=dict(frame),
    )


def _parse_rename_map(value: str):
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(f"invalid JSON rename map: {exc}") from exc
    if not isinstance(parsed, dict) or any(
        not isinstance(k, str) or not isinstance(v, str) for k, v in parsed.items()
    ):
        raise argparse.ArgumentTypeError("rename map must be a JSON object of string-to-string entries")
    return parsed


def _numeric_vector(value):
    if callable(getattr(value, "detach", None)):
        value = value.detach()
    if callable(getattr(value, "cpu", None)):
        value = value.cpu()
    if callable(getattr(value, "reshape", None)):
        value = value.reshape(-1)
    if callable(getattr(value, "tolist", None)):
        value = value.tolist()
    result = []
    def visit(item):
        if isinstance(item, (list, tuple)):
            for child in item:
                visit(child)
        elif isinstance(item, (int, float)) and not isinstance(item, bool):
            result.append(float(item))
    visit(value)
    return result


def _dataset_action_audit(dataset, frame, adapter):
    info = getattr(dataset.meta, "info", {})
    if not isinstance(info, Mapping):
        info = {}
    features = info.get("features", {}) if isinstance(info, Mapping) else {}
    action_feature = features.get("action", {}) if isinstance(features, Mapping) else {}
    state_feature = features.get("observation.state", {}) if isinstance(features, Mapping) else {}
    action_names = action_feature.get("names") if isinstance(action_feature, Mapping) else None
    state_names = state_feature.get("names") if isinstance(state_feature, Mapping) else None
    stats = getattr(dataset.meta, "stats", {})
    if not isinstance(stats, Mapping):
        stats = {}

    def summarize(key):
        item = stats.get(key)
        if not isinstance(item, Mapping):
            return None
        return {name: _numeric_vector(item[name]) for name in ("min", "max", "mean", "std", "count") if name in item}

    diagnostics = getattr(adapter, "last_action_diagnostics", None)
    if diagnostics is None:
        diagnostics = {}
    reference = _numeric_vector(frame.get("action"))
    proposal = diagnostics.get("postprocessed_output", [])
    raw = diagnostics.get("model_raw_output", [])
    action_stats = summarize("action") or {}
    checkpoint_action_stats = diagnostics.get("postprocessor_action_stats")
    stats_comparison = {}
    if isinstance(checkpoint_action_stats, Mapping):
        for stat_name in ("min", "max", "mean", "std", "q01", "q99", "q10", "q90"):
            if stat_name not in checkpoint_action_stats or stat_name not in action_stats:
                continue
            left = _numeric_vector(checkpoint_action_stats[stat_name])
            right = _numeric_vector(action_stats[stat_name])
            if len(left) == len(right) and left:
                differences = [abs(a - b) for a, b in zip(left, right)]
                max_difference = max(differences)
                stats_comparison[stat_name] = {
                    "matches_dataset_within_1e-6": max_difference <= 1e-6,
                    "max_absolute_difference": max_difference,
                }
    channels = []
    width = max(len(action_names or []), len(reference), len(proposal), len(raw))
    for index in range(width):
        channels.append({
            "index": index,
            "dataset_feature_name": action_names[index] if action_names and index < len(action_names) else None,
            "dataset_reference_value": reference[index] if index < len(reference) else None,
            "model_raw_value": raw[index] if index < len(raw) else None,
            "postprocessed_proposal_value": proposal[index] if index < len(proposal) else None,
            "dataset_action_min": action_stats.get("min", [])[index] if index < len(action_stats.get("min", [])) else None,
            "dataset_action_max": action_stats.get("max", [])[index] if index < len(action_stats.get("max", [])) else None,
            "dataset_action_mean": action_stats.get("mean", [])[index] if index < len(action_stats.get("mean", [])) else None,
            "dataset_action_std": action_stats.get("std", [])[index] if index < len(action_stats.get("std", [])) else None,
        })
    return {
        "dataset_action_feature_names": action_names,
        "dataset_state_feature_names": state_names,
        "dataset_action_stats": action_stats,
        "dataset_state_stats": summarize("observation.state"),
        "action_normalization_mapping": {
            str(key): str(getattr(value, "value", value))
            for key, value in getattr(adapter.config, "normalization_mapping", {}).items()
        },
        "postprocessor": {
            "class": diagnostics.get("postprocessor_class"),
            "steps": diagnostics.get("postprocessor_steps", []),
            "checkpoint_action_stats": checkpoint_action_stats,
            "dataset_stats_comparison": stats_comparison,
        },
        "model_raw_output": {
            "shape": diagnostics.get("model_raw_shape"),
            "values": raw,
        },
        "postprocessed_output": {
            "shape": diagnostics.get("postprocessed_shape"),
            "values": proposal,
        },
        "channels": channels,
        "comparability": "not_established: channel names/order and physical units must be verified before computing prediction error",
    }


def _feature_report(features):
    result = {}
    for key, feature in features.items():
        kind = getattr(getattr(feature, "type", None), "value", getattr(feature, "type", None))
        shape = getattr(feature, "shape", None)
        result[key] = {"type": str(kind), "shape": list(shape) if shape is not None else None}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default="lerobot/libero")
    parser.add_argument("--episode", type=int, default=0)
    parser.add_argument("--step", type=int, default=0, help="frame offset within the episode")
    parser.add_argument("--robot-id", default="smolvla-smoke")
    parser.add_argument("--checkpoint", default="lerobot/smolvla_base")
    parser.add_argument("--rename-map", type=_parse_rename_map, default={},
                        help="JSON mapping from dataset feature names to checkpoint feature names")
    parser.add_argument("--empty-cameras", type=int, default=1,
                        help="number of absent visual slots to mask (1 for this two-camera dataset and three-camera base checkpoint)")
    parser.add_argument("--output", help="optional JSON report path")
    parser.add_argument("--trace-output", help="optional JSONL path; appends an auditable observation/proposal record")
    args = parser.parse_args(argv)
    if args.episode < 0 or args.step < 0:
        parser.error("--episode and --step must be non-negative")
    if args.empty_cameras < 0:
        parser.error("--empty-cameras must be non-negative")

    try:
        import torch
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        raise SystemExit(
            'Install a compatible LeRobot environment with SmolVLA dependencies '
            '(official guide: pip install "lerobot[smolvla]")'
        ) from exc

    dataset = LeRobotDataset(args.dataset_id)
    episodes = dataset.meta.episodes
    if args.episode >= len(episodes):
        raise SystemExit(f"Episode {args.episode} is out of range; dataset has {len(episodes)} episodes")
    first = int(episodes["dataset_from_index"][args.episode])
    last = int(episodes["dataset_to_index"][args.episode])
    frame_index = first + args.step
    if frame_index >= last:
        raise SystemExit(f"Step {args.step} is out of range for episode {args.episode} (length {last-first})")
    frame = dict(dataset[frame_index])
    observation = observation_from_lerobot_frame(
        frame, f"{args.dataset_id}:episode-{args.episode}", args.robot_id, args.step
    )

    adapter = LeRobotSmolVLAAdapter.from_pretrained(
        checkpoint=args.checkpoint, rename_map=args.rename_map,
        empty_cameras=args.empty_cameras,
    )
    adapter.reset()
    started = time.perf_counter()
    proposal = adapter.propose(observation)
    elapsed = time.perf_counter() - started

    try:
        lerobot_version = version("lerobot")
    except PackageNotFoundError:
        lerobot_version = "unknown"

    action_audit = _dataset_action_audit(dataset, frame, adapter)
    trace_path = None
    if args.trace_output:
        trace_record = build_smolvla_trace_record(
            observation=observation, proposal=proposal, frame=frame,
            dataset_id=args.dataset_id, episode=args.episode, step=args.step,
            frame_index=frame_index, checkpoint=args.checkpoint,
            checkpoint_config_class=type(adapter.config).__name__,
            checkpoint_input_features=_feature_report(adapter.input_features),
            rename_map=args.rename_map, empty_cameras=args.empty_cameras,
            device=str(adapter.device), python_version=platform.python_version(),
            torch_version=torch.__version__, lerobot_version=lerobot_version,
            inference_seconds=elapsed, action_audit=action_audit,
        )
        trace_path = str(append_trace_jsonl(args.trace_output, trace_record))

    report = {
        "status": "success",
        "checkpoint": args.checkpoint,
        "checkpoint_config_class": type(adapter.config).__name__,
        "checkpoint_input_features": _feature_report(adapter.input_features),
        "dataset_id": args.dataset_id,
        "dataset_episode_count": len(episodes),
        "episode": args.episode,
        "step": args.step,
        "frame_index": frame_index,
        "rename_map": args.rename_map,
        "empty_cameras": args.empty_cameras,
        "device": str(adapter.device),
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "inference_seconds": elapsed,
        "action_shape": proposal.action["action_shape"],
        "action_values": len(proposal.action["action_chunk"]),
        "action_chunk": list(proposal.action["action_chunk"]),
        "action_audit": action_audit,
        "action_finite": all(math.isfinite(x) for x in proposal.action["action_chunk"]),
        "trace_output": trace_path,
        "executed": False,
        "safety_note": "offline proposal only; no robot connection or action execution",
    }
    encoded = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
