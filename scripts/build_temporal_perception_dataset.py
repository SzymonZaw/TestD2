"""Build an episode-disjoint RGB temporal-perception pilot from pinned LeRobot data.

Offline only: no VLA policy weights, action execution, simulator, or robot link.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
from typing import Any, Iterator

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from vla_team.feature_temporal import TemporalPerceptionSample, fit_temporal_perception_profile
from vla_team.image_features import RGBImageFeatureExtractor
from vla_team.perception_dataset import (
    conservative_alarm_threshold, grouped_metrics, split_episode_ids,
)

DATASET_ID = "lerobot/svla_so100_pickplace"
DATASET_REVISION = "728583b5eaf9e739a7f119e2def466fa1d552402"
CAMERA_KEYS = {
    "top": "observation.images.top",
    "wrist": "observation.images.wrist",
}
IMAGE_SIZE = (64, 64)
CORRUPTIONS = (
    "brightness", "contrast", "blur", "occlusion", "channel_dropout",
    "camera_blackout",
)


def _scalar(value: Any, name: str) -> int:
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise ValueError(f"{name} must be an integer scalar")
    return int(value)


def _to_pil(value: Any) -> Image.Image:
    if hasattr(value, "detach"):
        value = value.detach()
    if hasattr(value, "cpu"):
        value = value.cpu()
    if hasattr(value, "numpy"):
        value = value.numpy()
    array = np.asarray(value)
    if array.ndim != 3:
        raise ValueError(f"camera frame must be rank 3, got shape {array.shape}")
    if array.shape[0] in (3, 4) and array.shape[-1] not in (3, 4):
        array = np.transpose(array, (1, 2, 0))
    if array.shape[-1] not in (3, 4):
        raise ValueError(f"camera frame must have 3 or 4 channels, got {array.shape}")
    if np.issubdtype(array.dtype, np.floating):
        if not np.isfinite(array).all():
            raise ValueError("camera frame contains non-finite pixels")
        low, high = float(array.min()), float(array.max())
        if low < 0 or high > 255:
            raise ValueError("floating camera pixels must be in [0, 1] or [0, 255]")
        if high <= 1:
            array = array * 255.0
    array = np.clip(array, 0, 255).astype(np.uint8)
    return Image.fromarray(array).convert("RGB").resize(
        IMAGE_SIZE, resample=Image.Resampling.BILINEAR
    )


def _corrupt(images: dict[str, Image.Image], condition: str) -> dict[str, Image.Image]:
    """Apply one deterministic corruption to the current frame only."""
    result = dict(images)
    if condition == "nominal":
        return result
    if condition == "brightness":
        return {key: ImageEnhance.Brightness(image).enhance(0.35)
                for key, image in images.items()}
    if condition == "contrast":
        return {key: ImageEnhance.Contrast(image).enhance(0.25)
                for key, image in images.items()}
    if condition == "blur":
        return {key: image.filter(ImageFilter.GaussianBlur(radius=3.0))
                for key, image in images.items()}
    if condition == "occlusion":
        for key, image in images.items():
            altered = image.copy()
            draw = ImageDraw.Draw(altered)
            width, height = altered.size
            draw.rectangle(
                (width // 4, height // 4, 3 * width // 4, 3 * height // 4),
                fill=(0, 0, 0),
            )
            result[key] = altered
        return result
    if condition == "channel_dropout":
        for key, image in images.items():
            array = np.asarray(image).copy()
            array[:, :, 0] = 0
            result[key] = Image.fromarray(array)
        return result
    if condition == "camera_blackout":
        camera = sorted(images)[0]
        result[camera] = Image.new("RGB", images[camera].size, (0, 0, 0))
        return result
    raise ValueError(f"unknown corruption condition: {condition}")


def _iter_transitions(dataset, extractor: RGBImageFeatureExtractor,
                      max_frames: int | None = None) -> Iterator[dict[str, Any]]:
    """Stream consecutive transitions; only previous feature vectors persist."""
    previous_by_episode: dict[str, tuple[int, tuple[float, ...]]] = {}
    limit = min(len(dataset), max_frames) if max_frames is not None else len(dataset)
    for dataset_index in range(limit):
        frame = dataset[dataset_index]
        if "episode_index" not in frame or "frame_index" not in frame:
            raise ValueError("dataset frames must expose episode_index and frame_index")
        episode_id = str(_scalar(frame["episode_index"], "episode_index"))
        step = _scalar(frame["frame_index"], "frame_index")
        images = {}
        for camera_id, key in CAMERA_KEYS.items():
            if key not in frame:
                raise ValueError(f"pinned dataset frame is missing required camera {key!r}")
            images[camera_id] = _to_pil(frame[key])
        current = extractor.extract_cameras(images).features
        previous = previous_by_episode.get(episode_id)
        if previous is not None:
            previous_step, previous_features = previous
            if step != previous_step + 1:
                raise ValueError(
                    f"non-consecutive frame indices in episode {episode_id}: "
                    f"{previous_step} -> {step}; refusing to bridge temporal gap"
                )
            yield {
                "episode_id": episode_id,
                "step_index": step,
                "features": current,
                "previous_features": previous_features,
                "images": images,
            }
        previous_by_episode[episode_id] = (step, current)


def _write_jsonl(path: Path, records: Iterator[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default=DATASET_ID)
    parser.add_argument("--dataset-revision", default=DATASET_REVISION)
    parser.add_argument("--output-dir", default="results/temporal-perception-rgb-pilot")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--max-frames", type=int, default=None,
                        help="optional smoke limit; may leave too few complete episodes")
    parser.add_argument("--target-calibration-fpr", type=float, default=0.05)
    args = parser.parse_args(argv)
    if args.dataset_id != DATASET_ID or args.dataset_revision != DATASET_REVISION:
        raise SystemExit("Dataset ID/revision are pinned; create a new protocol for other data.")
    if args.max_frames is not None and args.max_frames < 1:
        raise SystemExit("--max-frames must be positive")
    if not 0 < args.target_calibration_fpr < 1:
        raise SystemExit("--target-calibration-fpr must be in (0, 1)")

    from lerobot.datasets.lerobot_dataset import LeRobotDataset

    dataset = LeRobotDataset(args.dataset_id, revision=args.dataset_revision)
    extractor = RGBImageFeatureExtractor(grid_size=4)
    feature_extractor_id = (
        extractor.feature_extractor_id + ":cameras=top,wrist:resize=64x64_bilinear"
    )

    # Pass 1: retain only compact nominal feature vectors, never decoded images.
    nominal_transitions = []
    for transition in _iter_transitions(dataset, extractor, args.max_frames):
        nominal_transitions.append({
            key: transition[key] for key in
            ("episode_id", "step_index", "features", "previous_features")
        })
    eligible_episode_ids = sorted({row["episode_id"] for row in nominal_transitions})
    if len(eligible_episode_ids) < 4:
        raise SystemExit(
            f"Only {len(eligible_episode_ids)} episodes contain consecutive transitions; "
            "need >=4. Remove --max-frames or increase it."
        )
    split_by_episode = split_episode_ids(eligible_episode_ids, seed=args.seed)
    train_rows = [row for row in nominal_transitions
                  if split_by_episode[row["episode_id"]] == "training_nominal"]
    train_samples = [
        TemporalPerceptionSample(
            episode_id=row["episode_id"], robot_id="so100",
            step_index=row["step_index"], features=row["features"],
            previous_features=row["previous_features"],
        )
        for row in train_rows
    ]
    if len({x.episode_id for x in train_samples}) < 2 or len(train_samples) < 2:
        raise SystemExit("Training split lacks two episodes/two transitions.")
    profile = fit_temporal_perception_profile(
        train_samples, feature_extractor_id=feature_extractor_id
    )

    transition_counts: dict[str, int] = defaultdict(int)
    calibration_scores: list[float] = []
    test_scores_by_condition: dict[str, list[float]] = defaultdict(list)

    def output_records() -> Iterator[dict[str, Any]]:
        # Pass 2: re-read one frame at a time; stream records to disk.
        for transition in _iter_transitions(dataset, extractor, args.max_frames):
            episode_id = transition["episode_id"]
            split = split_by_episode.get(episode_id)
            if split is None:
                raise ValueError(f"episode {episode_id} changed between dataset passes")
            step = transition["step_index"]
            previous = transition["previous_features"]
            transition_counts[split] += 1
            conditions = ("nominal",) if split == "training_nominal" else ("nominal",) + CORRUPTIONS
            for condition in conditions:
                extracted = extractor.extract_cameras(_corrupt(transition["images"], condition))
                score = profile.score(
                    episode_id=episode_id, robot_id="so100", step_index=step,
                    features=extracted.features, previous_features=previous,
                    feature_extractor_id=feature_extractor_id,
                ).score
                if split == "calibration" and condition == "nominal":
                    calibration_scores.append(score)
                if split == "test":
                    test_scores_by_condition[condition].append(score)
                yield {
                    "episode_id": episode_id,
                    "robot_id": "so100",
                    "step_index": step,
                    "split": split,
                    "condition": condition,
                    "label_corrupted": condition != "nominal",
                    "features": list(extracted.features),
                    "previous_features": list(previous),
                    "score": score,
                    "feature_extractor_id": feature_extractor_id,
                    "score_definition": profile.score_definition,
                }

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    _write_jsonl(output / "perception_samples.jsonl", output_records())
    if not calibration_scores:
        raise SystemExit("Calibration split produced no nominal transitions.")
    threshold = conservative_alarm_threshold(
        calibration_scores, args.target_calibration_fpr
    )
    if not test_scores_by_condition.get("nominal"):
        raise SystemExit("Test split produced no nominal transitions.")
    metric_rows = [
        {"condition": condition, "score": score}
        for condition, scores in test_scores_by_condition.items()
        for score in scores
    ]
    metrics = grouped_metrics(metric_rows, threshold)
    episode_counts = {
        split: sum(value == split for value in split_by_episode.values())
        for split in ("training_nominal", "calibration", "test")
    }
    manifest = {
        "protocol": "rgb_temporal_corruption_episode_disjoint_v0.1",
        "dataset_id": args.dataset_id,
        "dataset_revision": args.dataset_revision,
        "seed": args.seed,
        "max_frames": args.max_frames,
        "split_by_episode": split_by_episode,
        "episode_counts": episode_counts,
        "transition_counts": dict(transition_counts),
        "camera_keys": CAMERA_KEYS,
        "image_preprocessing": "RGB resize 64x64 bilinear before feature extraction",
        "feature_extractor_id": feature_extractor_id,
        "feature_dimension": len(nominal_transitions[0]["features"]),
        "corruptions": list(CORRUPTIONS),
        "corruption_policy": "current frame only; previous frame remains nominal",
        "target_calibration_fpr": args.target_calibration_fpr,
        "calibration_nominal_transitions": len(calibration_scores),
        "calibration_nominal_false_alarm_rate": sum(
            score >= threshold for score in calibration_scores
        ) / len(calibration_scores),
        "calibrated_threshold": threshold,
        "test_metrics_by_condition": metrics,
        "limitations": [
            "handcrafted RGB descriptor, not a semantic vision encoder",
            "synthetic corruptions do not establish object-recognition failure",
            "episode grouping relies on pinned LeRobot episode_index/frame_index",
            "single SO100 dataset stream; not a multi-robot experiment",
            "no VLA policy inference, action execution, simulator, or robot connection",
        ],
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output_dir": str(output),
        "episode_counts": episode_counts,
        "transition_counts": dict(transition_counts),
        "feature_extractor_id": feature_extractor_id,
        "calibrated_threshold": threshold,
        "calibration_nominal_false_alarm_rate": manifest["calibration_nominal_false_alarm_rate"],
        "test_metrics_by_condition": metrics,
        "executed": False,
        "robot_connected": False,
    }, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
