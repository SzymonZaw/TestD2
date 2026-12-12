"""Opt-in offline SmolVLA smoke test on a LeRobot dataset frame.

This command downloads/loads the requested dataset and checkpoint. It performs
one inference only and never connects to or commands a physical robot.
"""
from __future__ import annotations

import argparse
import json
import time

from .smolvla_adapter import LeRobotSmolVLAAdapter
from .vla_interface import VLAObservation


def observation_from_lerobot_frame(frame, episode_id: str, robot_id: str, step_index: int):
    """Adapt one raw LeRobot frame to the backend-neutral observation contract."""
    if not isinstance(frame, dict):
        frame = dict(frame)
    task = frame.get("task")
    if isinstance(task, (list, tuple)) and len(task) == 1:
        task = task[0]
    if not isinstance(task, str) or not task.strip():
        raise ValueError("LeRobot frame must contain a non-empty string 'task' field")
    return VLAObservation(
        episode_id=episode_id,
        robot_id=robot_id,
        step_index=step_index,
        instruction=task,
        observation=frame,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default="lerobot/libero")
    parser.add_argument("--episode", type=int, default=0)
    parser.add_argument("--robot-id", default="smolvla-smoke")
    parser.add_argument("--checkpoint", default="lerobot/smolvla_base")
    args = parser.parse_args(argv)
    if args.episode < 0:
        parser.error("--episode must be non-negative")

    try:
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        raise SystemExit(
            'Install LeRobot with SmolVLA dependencies first '
            '(official setup: pip install -e ".[smolvla]")'
        ) from exc

    dataset = LeRobotDataset(args.dataset_id)
    episodes = dataset.meta.episodes
    if args.episode >= len(episodes):
        raise SystemExit(
            f"Episode {args.episode} is out of range; dataset has {len(episodes)} episodes"
        )
    frame_index = int(episodes["dataset_from_index"][args.episode])
    frame = dict(dataset[frame_index])
    observation = observation_from_lerobot_frame(
        frame, f"{args.dataset_id}:episode-{args.episode}", args.robot_id, 0
    )
    adapter = LeRobotSmolVLAAdapter.from_pretrained(
        batch_builder=lambda obs: {**dict(obs.observation), "task": obs.instruction},
        checkpoint=args.checkpoint,
    )
    adapter.reset()
    started = time.perf_counter()
    proposal = adapter.propose(observation)
    elapsed = time.perf_counter() - started
    result = {
        "status": "success",
        "checkpoint": args.checkpoint,
        "dataset_id": args.dataset_id,
        "episode": args.episode,
        "frame_index": frame_index,
        "inference_seconds": elapsed,
        "action_shape": proposal.action["action_shape"],
        "action_values": len(proposal.action["action_chunk"]),
        "executed": False,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
