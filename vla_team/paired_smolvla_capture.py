"""Capture paired offline SmolVLA proposals from two synchronized LeRobot recordings.

This is paired offline inference, not a physical multi-robot experiment. Each
agent has its own dataset recording and checkpoint. Actions are never executed.
"""
from __future__ import annotations

import argparse
import json
import platform
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .smolvla_adapter import LeRobotSmolVLAAdapter
from .smolvla_smoke import _feature_report, _dataset_action_audit, observation_from_lerobot_frame
from .trace_store import append_trace_jsonl, build_smolvla_trace_record


def _revision(value: str | None) -> str | None:
    return value if value else None


def _frame_bounds(dataset, episode: int) -> tuple[int, int]:
    episodes = dataset.meta.episodes
    if episode < 0 or episode >= len(episodes):
        raise ValueError(f"episode {episode} out of range; dataset has {len(episodes)} episodes")
    return int(episodes["dataset_from_index"][episode]), int(episodes["dataset_to_index"][episode])


def _task(frame) -> str:
    value = frame.get("task")
    if isinstance(value, (list, tuple)) and len(value) == 1:
        value = value[0]
    if not isinstance(value, str) or not value.strip():
        raise ValueError("paired dataset frame must contain a non-empty task instruction")
    return value


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-a", required=True)
    parser.add_argument("--dataset-b", required=True)
    parser.add_argument("--revision-a")
    parser.add_argument("--revision-b")
    parser.add_argument("--episode-a", type=int, default=0)
    parser.add_argument("--episode-b", type=int, default=0)
    parser.add_argument("--step-start", type=int, default=0)
    parser.add_argument("--steps", type=int, default=1)
    parser.add_argument("--robot-a", default="robot-a")
    parser.add_argument("--robot-b", default="robot-b")
    parser.add_argument("--checkpoint-a", required=True)
    parser.add_argument("--checkpoint-b", required=True)
    parser.add_argument("--condition", required=True,
                        help="pre-registered experimental condition label")
    parser.add_argument("--pair-episode-id", required=True,
                        help="stable ID for this paired recording/episode")
    parser.add_argument("--cluster-id", required=True,
                        help="independent resampling unit shared by dependent recordings")
    parser.add_argument("--rename-map", default='{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}')
    parser.add_argument("--empty-cameras", type=int, default=1)
    parser.add_argument("--output", required=True, help="append-only paired trace JSONL")
    args = parser.parse_args(argv)
    if args.steps < 1 or args.step_start < 0 or args.episode_a < 0 or args.episode_b < 0:
        parser.error("steps must be positive; episode and step indices must be non-negative")
    if not args.robot_a.strip() or not args.robot_b.strip() or args.robot_a == args.robot_b:
        parser.error("robot IDs must be non-empty and distinct")
    if args.empty_cameras < 0:
        parser.error("--empty-cameras must be non-negative")
    try:
        rename_map = json.loads(args.rename_map)
    except json.JSONDecodeError as exc:
        parser.error(f"invalid --rename-map JSON: {exc}")
    if not isinstance(rename_map, dict) or any(not isinstance(k, str) or not isinstance(v, str)
                                               for k, v in rename_map.items()):
        parser.error("--rename-map must be a JSON object of string-to-string entries")

    try:
        import torch
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        raise SystemExit('Install a compatible LeRobot environment: pip install "lerobot[smolvla]"') from exc

    dataset_a = LeRobotDataset(args.dataset_a, revision=_revision(args.revision_a))
    dataset_b = LeRobotDataset(args.dataset_b, revision=_revision(args.revision_b))
    first_a, last_a = _frame_bounds(dataset_a, args.episode_a)
    first_b, last_b = _frame_bounds(dataset_b, args.episode_b)
    if first_a + args.step_start + args.steps > last_a:
        raise SystemExit("requested step range exceeds robot A episode length")
    if first_b + args.step_start + args.steps > last_b:
        raise SystemExit("requested step range exceeds robot B episode length")

    adapter_a = LeRobotSmolVLAAdapter.from_pretrained(
        checkpoint=args.checkpoint_a, rename_map=rename_map, empty_cameras=args.empty_cameras)
    adapter_b = LeRobotSmolVLAAdapter.from_pretrained(
        checkpoint=args.checkpoint_b, rename_map=rename_map, empty_cameras=args.empty_cameras)
    adapter_a.reset()
    adapter_b.reset()
    try:
        lerobot_version = version("lerobot")
    except PackageNotFoundError:
        lerobot_version = "unknown"

    output = Path(args.output)
    records_written = 0
    for offset in range(args.steps):
        step = args.step_start + offset
        frame_a = dict(dataset_a[first_a + step])
        frame_b = dict(dataset_b[first_b + step])
        task_a, task_b = _task(frame_a), _task(frame_b)
        if task_a != task_b:
            raise SystemExit(
                f"task mismatch at paired step {step}: A={task_a!r}, B={task_b!r}; "
                "do not pair non-equivalent task instructions")
        episode_id = args.pair_episode_id
        obs_a = observation_from_lerobot_frame(frame_a, episode_id, args.robot_a, step)
        obs_b = observation_from_lerobot_frame(frame_b, episode_id, args.robot_b, step)

        for robot_id, dataset, frame, observation, adapter, dataset_id, dataset_revision, episode_index, frame_index in (
            (args.robot_a, dataset_a, frame_a, obs_a, adapter_a, args.dataset_a, args.revision_a, args.episode_a, first_a + step),
            (args.robot_b, dataset_b, frame_b, obs_b, adapter_b, args.dataset_b, args.revision_b, args.episode_b, first_b + step),
        ):
            started = time.perf_counter()
            proposal = adapter.propose(observation)
            elapsed = time.perf_counter() - started
            record = build_smolvla_trace_record(
                observation=observation, proposal=proposal, frame=frame,
                dataset_id=dataset_id, episode=episode_index, step=step,
                frame_index=frame_index, checkpoint=adapter._checkpoint,
                checkpoint_config_class=type(adapter.config).__name__,
                checkpoint_input_features=_feature_report(adapter.input_features),
                rename_map=rename_map, empty_cameras=args.empty_cameras,
                device=str(adapter.device), python_version=platform.python_version(),
                torch_version=torch.__version__, lerobot_version=lerobot_version,
                inference_seconds=elapsed,
                action_audit=_dataset_action_audit(dataset, frame, adapter),
            )
            record["pairing"] = {
                "pair_episode_id": args.pair_episode_id,
                "paired_trace_id": f"{args.pair_episode_id}:step-{step}:{robot_id}",
                "cluster_id": args.cluster_id,
                "condition": args.condition,
                "robot_id": robot_id,
                "paired_robot_ids": [args.robot_a, args.robot_b],
                "paired_step": step,
                "pairing_type": "offline_paired_recordings",
                "task_match_verified": True,
                "dataset_revision": dataset_revision,
                "dataset_revision_note": "null means the caller did not pin an immutable revision",
            }
            append_trace_jsonl(output, record)
            records_written += 1

    print(json.dumps({
        "status": "success", "records_written": records_written,
        "pair_episode_id": args.pair_episode_id, "condition": args.condition,
        "robot_ids": [args.robot_a, args.robot_b], "output": str(output),
        "execution": "not_executed", "physical_robot_connected": False,
        "evidence_level": "offline_paired_recordings_not_physical_multi_robot",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
