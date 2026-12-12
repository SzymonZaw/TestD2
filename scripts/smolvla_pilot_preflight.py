"""Read-only preflight for the SO100 SmolVLA fine-tuning pilot."""
from __future__ import annotations

import argparse
import json
import math
import sys
from importlib.metadata import PackageNotFoundError, version

EXPECTED_ACTION_NAMES = [
    "main_shoulder_pan", "main_shoulder_lift", "main_elbow_flex",
    "main_wrist_flex", "main_wrist_roll", "main_gripper",
]
EXPECTED_CAMERA_KEYS = {"observation.images.top", "observation.images.wrist"}
DATASET_REVISION = "728583b5eaf9e739a7f119e2def466fa1d552402"


def _plain(value):
    if callable(getattr(value, "detach", None)):
        value = value.detach()
    if callable(getattr(value, "cpu", None)):
        value = value.cpu()
    if callable(getattr(value, "tolist", None)):
        value = value.tolist()
    return value


def _vector(value, label):
    value = _plain(value)
    if not isinstance(value, (list, tuple)) or len(value) != 6:
        raise ValueError(f"{label} must contain exactly six values")
    result = [float(item) for item in value]
    if not all(math.isfinite(item) for item in result):
        raise ValueError(f"{label} contains non-finite values")
    return result


def validate_dataset_metadata(info, stats):
    if not isinstance(info, dict) or not isinstance(info.get("features"), dict):
        raise ValueError("dataset metadata has no features mapping")
    features = info["features"]
    missing = sorted(EXPECTED_CAMERA_KEYS - set(features))
    if missing:
        raise ValueError(f"dataset is missing camera features: {missing}")
    for key in ("observation.state", "action"):
        feature = features.get(key)
        if not isinstance(feature, dict) or math.prod(feature.get("shape", [])) != 6:
            raise ValueError(f"{key} must have six values")
    action_names = features["action"].get("names")
    if action_names != EXPECTED_ACTION_NAMES:
        raise ValueError(f"Unexpected action channel order: {action_names!r}")
    state_names = features["observation.state"].get("names")
    if state_names is not None and state_names != EXPECTED_ACTION_NAMES:
        raise ValueError(f"Unexpected state channel order: {state_names!r}")
    if not isinstance(stats, dict):
        raise ValueError("dataset statistics are missing")
    for key in ("observation.state", "action"):
        values = stats.get(key)
        if not isinstance(values, dict):
            raise ValueError(f"statistics missing {key!r}")
        for stat in ("min", "max", "mean", "std"):
            _vector(values.get(stat), f"{key}.{stat}")
        if any(x <= 0 for x in _vector(values["std"], f"{key}.std")):
            raise ValueError(f"{key}.std must be positive")
    return {
        "camera_features": sorted(EXPECTED_CAMERA_KEYS),
        "state_shape": features["observation.state"]["shape"],
        "action_shape": features["action"]["shape"],
        "action_channel_names": action_names,
        "stats_features": ["observation.state", "action"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default="lerobot/svla_so100_pickplace")
    parser.add_argument("--dataset-revision", default=DATASET_REVISION)
    parser.add_argument("--require-cuda", action="store_true")
    args = parser.parse_args(argv)
    try:
        lerobot_version = version("lerobot")
    except PackageNotFoundError:
        raise SystemExit("LeRobot is not installed in the active environment.")
    if lerobot_version != "0.4.4":
        raise SystemExit(
            f"This procedure is pinned to LeRobot 0.4.4; found {lerobot_version}. "
            "Do not mix CLI assumptions across versions."
        )
    try:
        import torch
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        raise SystemExit(f"Could not import LeRobot dependencies: {exc}") from exc
    cuda = bool(torch.cuda.is_available())
    if args.require_cuda and not cuda:
        raise SystemExit("CUDA unavailable; training was not started on CPU.")
    gpu = None
    if cuda:
        props = torch.cuda.get_device_properties(0)
        gpu = {
            "name": props.name,
            "total_vram_gib": round(props.total_memory / (1024 ** 3), 2),
        }
    print(f"LeRobot: {lerobot_version}; PyTorch: {torch.__version__}; CUDA: {cuda}")
    if gpu:
        print("GPU: " + json.dumps(gpu, ensure_ascii=False))
    dataset = LeRobotDataset(args.dataset_id, revision=args.dataset_revision)
    report = validate_dataset_metadata(dataset.meta.info, dataset.meta.stats)
    episodes = getattr(dataset.meta, "episodes", None)
    if episodes is None or len(episodes) == 0:
        raise SystemExit("Dataset metadata reports no episodes.")
    report.update({
        "dataset_id": args.dataset_id,
        "dataset_revision": args.dataset_revision,
        "episode_count": len(episodes),
        "lerobot_version": lerobot_version,
        "torch_version": torch.__version__,
        "cuda_available": cuda,
        "gpu": gpu,
        "training": "not_started",
        "hub_upload": False,
        "robot_execution": False,
    })
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("PREFLIGHT OK — no model loaded, no training started, no upload, no robot execution.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError) as exc:
        print(f"PREFLIGHT FAILED: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
