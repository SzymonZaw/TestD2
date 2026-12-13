"""Sequential offline SmolVLA inference over consecutive frames of one episode.

Proposals are recorded for temporal analysis; this module never executes actions.
"""
from __future__ import annotations

import argparse
import json
import platform
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .smolvla_smoke import (
    _dataset_action_audit,
    _feature_report,
    _parse_rename_map,
    observation_from_lerobot_frame,
)
from .smolvla_adapter import LeRobotSmolVLAAdapter
from .trace_store import append_trace_jsonl, build_smolvla_trace_record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default="lerobot/svla_so100_pickplace")
    parser.add_argument("--dataset-revision", required=True,
                        help="immutable dataset commit/revision used for this run")
    parser.add_argument("--episode", type=int, default=0)
    parser.add_argument("--start-step", type=int, default=0)
    parser.add_argument("--num-steps", type=int, default=16)
    parser.add_argument("--robot-id", default="so100-offline")
    parser.add_argument("--checkpoint", required=True,
                        help="local fine-tuned checkpoint path or pinned Hub identifier")
    parser.add_argument("--rename-map", type=_parse_rename_map, default={
        "observation.images.top": "observation.images.camera1",
        "observation.images.wrist": "observation.images.camera2",
    })
    parser.add_argument("--empty-cameras", type=int, default=1)
    parser.add_argument("--trace-output", required=True,
                        help="JSONL output; records append and are never overwritten")
    args = parser.parse_args(argv)

    if args.episode < 0 or args.start_step < 0 or args.num_steps < 1:
        parser.error("episode/start-step must be non-negative and num-steps must be positive")
    if args.empty_cameras < 0:
        parser.error("empty-cameras must be non-negative")

    try:
        import torch
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        raise SystemExit(
            'Install a compatible LeRobot environment with SmolVLA dependencies '
            '(official guide: pip install "lerobot[smolvla]")'
        ) from exc

    dataset = LeRobotDataset(args.dataset_id, revision=args.dataset_revision)
    episodes = dataset.meta.episodes
    if args.episode >= len(episodes):
        raise SystemExit(
            f"Episode {args.episode} is out of range; dataset has {len(episodes)} episodes"
        )
    first = int(episodes["dataset_from_index"][args.episode])
    last = int(episodes["dataset_to_index"][args.episode])
    stop_step = args.start_step + args.num_steps
    if first + stop_step > last:
        raise SystemExit(
            f"Requested steps [{args.start_step}, {stop_step}) exceed episode "
            f"{args.episode} length {last - first}"
        )

    adapter = LeRobotSmolVLAAdapter.from_pretrained(
        checkpoint=args.checkpoint,
        rename_map=args.rename_map,
        empty_cameras=args.empty_cameras,
    )
    adapter.reset()
    try:
        lerobot_version = version("lerobot")
    except PackageNotFoundError:
        lerobot_version = "unknown"

    episode_id = f"{args.dataset_id}@{args.dataset_revision}:episode-{args.episode}"
    records_written = 0
    inference_seconds = []
    for step in range(args.start_step, stop_step):
        frame_index = first + step
        frame = dict(dataset[frame_index])
        observation = observation_from_lerobot_frame(
            frame, episode_id, args.robot_id, step
        )
        started = time.perf_counter()
        proposal = adapter.propose(observation)
        elapsed = time.perf_counter() - started
        inference_seconds.append(elapsed)

        record = build_smolvla_trace_record(
            observation=observation,
            proposal=proposal,
            frame=frame,
            dataset_id=args.dataset_id,
            episode=args.episode,
            step=step,
            frame_index=frame_index,
            checkpoint=args.checkpoint,
            checkpoint_config_class=type(adapter.config).__name__,
            checkpoint_input_features=_feature_report(adapter.input_features),
            rename_map=args.rename_map,
            empty_cameras=args.empty_cameras,
            device=str(adapter.device),
            python_version=platform.python_version(),
            torch_version=torch.__version__,
            lerobot_version=lerobot_version,
            inference_seconds=elapsed,
            action_audit=_dataset_action_audit(dataset, frame, adapter),
        )
        append_trace_jsonl(args.trace_output, record)
        records_written += 1
        print(json.dumps({
            "step": step,
            "frame_index": frame_index,
            "inference_seconds": elapsed,
            "proposal_finite": all(
                isinstance(value, (int, float)) and not isinstance(value, bool)
                and torch.isfinite(torch.tensor(float(value))).item()
                for value in proposal.action["action_chunk"]
            ),
            "executed": False,
        }, sort_keys=True), flush=True)

    summary = {
        "status": "success",
        "dataset_id": args.dataset_id,
        "dataset_revision": args.dataset_revision,
        "episode": args.episode,
        "start_step": args.start_step,
        "num_steps": records_written,
        "trace_output": str(Path(args.trace_output)),
        "mean_inference_seconds": sum(inference_seconds) / len(inference_seconds),
        "checkpoint": args.checkpoint,
        "executed": False,
        "physical_robot_connected": False,
        "interpretation": (
            "consecutive offline model proposals only; no task-success, "
            "fault-detection, causal-diagnosis, or safety claim"
        ),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
