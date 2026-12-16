"""Timestamp-aligned paired RGB anomaly analysis for real robot recordings.

This is a data-ingress and diagnostic baseline, not semantic vision or a
physical-robot driver. It consumes caller-recorded image files and timestamps;
it never reads fault labels or executes actions.
"""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from .feature_temporal import (
    TemporalPerceptionSample,
    TemporalPerceptionProfile,
    fit_temporal_perception_profile,
)
from .image_features import RGBImageFeatureExtractor
from .perception_dataset import conservative_alarm_threshold


_FRAME_KEYS = {"episode_id", "step_index", "robot_id", "camera_id", "timestamp", "image_path"}
_PROFILE_KEYS = {
    "feature_medians", "feature_scales", "delta_medians", "delta_scales",
    "saturation_z", "minimum_scale", "training_episodes",
    "training_transitions", "feature_extractor_id",
}


def load_frame_manifest(path: str | Path) -> list[dict[str, Any]]:
    """Read strict JSONL frame manifest; paths are resolved relative to the manifest."""
    source = Path(path).resolve()
    records = []
    with source.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if not isinstance(row, dict) or set(row) != _FRAME_KEYS:
                    raise ValueError(f"frame keys must be exactly {sorted(_FRAME_KEYS)}")
                for key in ("episode_id", "robot_id", "camera_id", "image_path"):
                    if not isinstance(row[key], str) or not row[key].strip():
                        raise ValueError(f"{key} must be a non-empty string")
                if isinstance(row["step_index"], bool) or not isinstance(row["step_index"], int) or row["step_index"] < 0:
                    raise ValueError("step_index must be a non-negative integer")
                timestamp = row["timestamp"]
                if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)) or not math.isfinite(float(timestamp)) or timestamp < 0:
                    raise ValueError("timestamp must be finite non-negative seconds")
                image_path = Path(row["image_path"])
                if not image_path.is_absolute():
                    image_path = source.parent / image_path
                row["image_path"] = str(image_path.resolve())
                if not image_path.is_file():
                    raise ValueError(f"image file does not exist: {image_path}")
                records.append(row)
            except (json.JSONDecodeError, TypeError, ValueError) as exc:
                raise ValueError(f"{source}:{line_number}: {exc}") from exc
    if not records:
        raise ValueError(f"{source}: no frame records")
    return records


def _paired_frames(records: Sequence[Mapping[str, Any]], robot_ids: tuple[str, ...],
                   max_skew_seconds: float) -> list[dict[str, Any]]:
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        raise ValueError("robot_ids must contain at least two unique IDs")
    if not math.isfinite(max_skew_seconds) or max_skew_seconds < 0:
        raise ValueError("max_skew_seconds must be finite and non-negative")
    grouped: dict[tuple[str, int, str], list[Mapping[str, Any]]] = defaultdict(list)
    identities = set()
    for row in records:
        if row["robot_id"] not in robot_ids:
            raise ValueError(f"unexpected robot_id {row['robot_id']!r}")
        key = (row["episode_id"], row["step_index"], row["robot_id"], row["camera_id"])
        if key in identities:
            raise ValueError(f"duplicate robot/camera frame identity: {key}")
        identities.add(key)
        grouped[(row["episode_id"], row["step_index"], row["robot_id"])].append(row)

    steps: dict[tuple[str, int], dict[str, list[Mapping[str, Any]]]] = defaultdict(dict)
    for (episode, step, robot), frames in grouped.items():
        steps[(episode, step)][robot] = sorted(frames, key=lambda x: x["camera_id"])
    output = []
    camera_sets: dict[str, tuple[str, ...]] = {}
    for (episode, step), by_robot in sorted(steps.items()):
        if set(by_robot) != set(robot_ids):
            raise ValueError(f"unpaired robot frames at {episode}:{step}; expected {robot_ids}")
        timestamps = []
        cameras = {}
        for robot in robot_ids:
            rows = by_robot[robot]
            camera_ids = tuple(row["camera_id"] for row in rows)
            if robot in camera_sets and camera_sets[robot] != camera_ids:
                raise ValueError(f"camera set changed for {robot}: {camera_sets[robot]} -> {camera_ids}")
            camera_sets[robot] = camera_ids
            robot_times = [float(row["timestamp"]) for row in rows]
            if max(robot_times) - min(robot_times) > max_skew_seconds:
                raise ValueError(f"intra-robot camera timestamp skew exceeds tolerance at {episode}:{step}:{robot}")
            timestamps.append(sum(robot_times) / len(robot_times))
            cameras[robot] = rows
        skew = max(timestamps) - min(timestamps)
        if skew > max_skew_seconds:
            raise ValueError(f"inter-robot timestamp skew {skew:.6f}s exceeds {max_skew_seconds:.6f}s at {episode}:{step}")
        output.append({
            "episode_id": episode, "step_index": step,
            "timestamp": sum(timestamps) / len(timestamps),
            "inter_robot_skew_seconds": skew, "robots": cameras,
        })
    # Each episode must have consecutive paired steps; a gap is never silently interpolated.
    previous: dict[str, int] = {}
    for item in output:
        episode, step = item["episode_id"], item["step_index"]
        if episode in previous and step != previous[episode] + 1:
            raise ValueError(f"non-consecutive paired steps in episode {episode!r}")
        previous[episode] = step
    return output


def _load_rgb(path: str):
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required to read RGB recordings; install Pillow>=10") from exc
    with Image.open(path) as image:
        return image.convert("RGB").copy()


def _features(paired: Sequence[Mapping[str, Any]], robot_ids: tuple[str, ...],
              extractor: RGBImageFeatureExtractor) -> list[dict[str, Any]]:
    result = []
    for item in paired:
        robots = {}
        for robot in robot_ids:
            images = {row["camera_id"]: _load_rgb(row["image_path"])
                      for row in item["robots"][robot]}
            extracted = extractor.extract_cameras(images)
            fingerprints = {}
            for row in item["robots"][robot]:
                raw = Path(row["image_path"]).read_bytes()
                fingerprints[row["camera_id"]] = hashlib.sha256(raw).hexdigest()
            robots[robot] = {
                "features": extracted.features,
                "feature_extractor_id": extracted.feature_extractor_id,
                "camera_ids": extracted.camera_ids,
                "image_sha256": fingerprints,
            }
        result.append({**item, "robots": robots})
    return result


def _episode_transitions(feature_rows: Sequence[Mapping[str, Any]], robot: str):
    previous: dict[str, tuple[int, tuple[float, ...]]] = {}
    for row in feature_rows:
        episode, step = row["episode_id"], row["step_index"]
        current = tuple(row["robots"][robot]["features"])
        if episode in previous:
            prev_step, prev_features = previous[episode]
            if step != prev_step + 1:
                raise ValueError(f"non-consecutive feature transitions for {robot}/{episode}")
            yield episode, step, current, prev_features
        previous[episode] = (step, current)


def fit_rgb_profiles(training_jsonl: str | Path, *, robot_ids: tuple[str, ...],
                     grid_size: int = 4, max_skew_seconds: float = 0.05):
    records = load_frame_manifest(training_jsonl)
    paired = _paired_frames(records, robot_ids, max_skew_seconds)
    feature_rows = _features(paired, robot_ids, RGBImageFeatureExtractor(grid_size))
    profiles = {}
    for robot in robot_ids:
        samples = []
        extractor_id = None
        for episode, step, current, previous in _episode_transitions(feature_rows, robot):
            # The extractor identity is pinned to the exact camera set.
            row = next(x for x in feature_rows if x["episode_id"] == episode and x["step_index"] == step)
            identity = row["robots"][robot]["feature_extractor_id"]
            if extractor_id is None:
                extractor_id = identity
            elif extractor_id != identity:
                raise ValueError(f"feature extractor/camera identity changed for {robot}")
            samples.append(TemporalPerceptionSample(
                episode, robot, step, tuple(current), tuple(previous), "training_nominal"
            ))
        profiles[robot] = fit_temporal_perception_profile(
            samples, feature_extractor_id=extractor_id
        )
    return profiles


def _score_rows(path: str | Path, profiles: Mapping[str, TemporalPerceptionProfile],
                robot_ids: tuple[str, ...], *, grid_size: int,
                max_skew_seconds: float) -> list[dict[str, Any]]:
    records = load_frame_manifest(path)
    paired = _paired_frames(records, robot_ids, max_skew_seconds)
    feature_rows = _features(paired, robot_ids, RGBImageFeatureExtractor(grid_size))
    previous: dict[tuple[str, str], tuple[int, tuple[float, ...]]] = {}
    scores = []
    for row in feature_rows:
        robot_scores = {}
        for robot in robot_ids:
            item = row["robots"][robot]
            profile = profiles[robot]
            if item["feature_extractor_id"] != profile.feature_extractor_id:
                raise ValueError(f"feature extractor/camera mismatch for {robot}")
            key = (row["episode_id"], robot)
            current = tuple(item["features"])
            prior = previous.get(key)
            if prior is None:
                score = None
            else:
                prior_step, prior_features = prior
                if row["step_index"] != prior_step + 1:
                    raise ValueError(f"non-consecutive evaluation steps for {robot}/{row['episode_id']}")
                score = profile.score(
                    episode_id=row["episode_id"], robot_id=robot,
                    step_index=row["step_index"], features=current,
                    previous_features=prior_features,
                    feature_extractor_id=item["feature_extractor_id"],
                )
            previous[key] = (row["step_index"], current)
            robot_scores[robot] = {
                "score": None if score is None else score.score,
                "feature_deviation": None if score is None else score.feature_deviation,
                "temporal_innovation": None if score is None else score.temporal_innovation,
                "image_sha256": item["image_sha256"],
                "camera_ids": list(item["camera_ids"]),
                "feature_extractor_id": item["feature_extractor_id"],
            }
        scores.append({
            "episode_id": row["episode_id"], "step_index": row["step_index"],
            "timestamp": row["timestamp"],
            "inter_robot_skew_seconds": row["inter_robot_skew_seconds"],
            "robot_scores": robot_scores,
        })
    return scores


def calibrate_rgb_thresholds(calibration_jsonl: str | Path,
                             profiles: Mapping[str, TemporalPerceptionProfile],
                             *, robot_ids: tuple[str, ...], target_fpr: float = 0.05,
                             grid_size: int = 4, max_skew_seconds: float = 0.05):
    rows = _score_rows(calibration_jsonl, profiles, robot_ids,
                       grid_size=grid_size, max_skew_seconds=max_skew_seconds)
    thresholds = {}
    for robot in robot_ids:
        values = [item["robot_scores"][robot]["score"] for item in rows
                  if item["robot_scores"][robot]["score"] is not None]
        thresholds[robot] = conservative_alarm_threshold(values, target_fpr)
    return thresholds


def diagnose_paired_rgb(scores: Sequence[Mapping[str, Any]], robot_ids: tuple[str, ...],
                        thresholds: Mapping[str, float], *, persistence_steps: int = 3):
    """Diagnose persistent relative RGB temporal anomalies; not semantic task failure."""
    if isinstance(persistence_steps, bool) or not isinstance(persistence_steps, int) or persistence_steps < 1:
        raise ValueError("persistence_steps must be a positive integer")
    histories: dict[str, deque[dict[str, bool] | None]] = {}
    output = []
    for row in scores:
        episode_id = str(row["episode_id"])
        history = histories.setdefault(
            episode_id, deque(maxlen=persistence_steps)
        )
        alarms = {}
        for robot in robot_ids:
            score = row["robot_scores"][robot]["score"]
            alarms[robot] = None if score is None else score >= thresholds[robot]
        history.append(None if any(value is None for value in alarms.values()) else
                       {robot: bool(alarms[robot]) for robot in robot_ids})
        status, candidates = "unknown", ()
        if len(history) == persistence_steps and all(item is not None for item in history):
            alarm_sets = [{robot for robot in robot_ids if item[robot]} for item in history]
            union = set.union(*alarm_sets)
            if not union:
                status = "identified"
            elif len(union) == 1 and all(item == union for item in alarm_sets):
                status, candidates = "identified", (next(iter(union)),)
            else:
                status = "ambiguous"
                candidates = tuple(robot for robot in robot_ids if robot in union)
        output.append({
            **row,
            "diagnosis": {
                "status": status, "candidate_faulty_robots": list(candidates),
                "method": "persistent_robot_relative_rgb_temporal_anomaly",
                "evidence_source": "timestamp_aligned_recorded_rgb_only",
                "interpretation_limit": "RGB temporal anomaly is not proof of semantic perception failure or a causal fault.",
            },
        })
    return output


def profile_to_dict(profile: TemporalPerceptionProfile) -> dict[str, Any]:
    return asdict(profile)


def run_paired_rgb_analysis(*, training_jsonl: str | Path,
                            calibration_jsonl: str | Path,
                            evaluation_jsonl: str | Path,
                            robot_ids: tuple[str, ...], output_jsonl: str | Path,
                            target_fpr: float = 0.05, grid_size: int = 4,
                            max_skew_seconds: float = 0.05,
                            persistence_steps: int = 3) -> dict[str, Any]:
    # Episode leakage across nominal training, calibration, and test is rejected.
    manifests = [load_frame_manifest(path) for path in
                 (training_jsonl, calibration_jsonl, evaluation_jsonl)]
    episode_sets = [{row["episode_id"] for row in manifest} for manifest in manifests]
    if any(episode_sets[i] & episode_sets[j] for i in range(3) for j in range(i + 1, 3)):
        raise ValueError("episode IDs must be disjoint across training, calibration, and evaluation")
    profiles = fit_rgb_profiles(training_jsonl, robot_ids=robot_ids,
                                grid_size=grid_size, max_skew_seconds=max_skew_seconds)
    thresholds = calibrate_rgb_thresholds(
        calibration_jsonl, profiles, robot_ids=robot_ids,
        target_fpr=target_fpr, grid_size=grid_size,
        max_skew_seconds=max_skew_seconds,
    )
    scores = _score_rows(evaluation_jsonl, profiles, robot_ids,
                         grid_size=grid_size, max_skew_seconds=max_skew_seconds)
    diagnosed = diagnose_paired_rgb(scores, robot_ids, thresholds,
                                    persistence_steps=persistence_steps)
    output = Path(output_jsonl)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        handle.write(json.dumps({
            "record_type": "metadata", "schema_version": "vla-team-paired-rgb-diagnosis-0.1",
            "robot_ids": list(robot_ids), "grid_size": grid_size,
            "max_skew_seconds": max_skew_seconds, "target_fpr": target_fpr,
            "persistence_steps": persistence_steps,
            "thresholds": thresholds,
            "profiles": {robot: profile_to_dict(profile) for robot, profile in profiles.items()},
            "split_episode_counts": [len(value) for value in episode_sets],
            "execution": "offline_recorded_rgb_analysis_no_actions_executed",
            "ground_truth_used_online": False,
        }, sort_keys=True, allow_nan=False) + "\n")
        for row in diagnosed:
            handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
    return {
        "status": "success", "records_written": len(diagnosed),
        "thresholds": thresholds, "output": str(output),
        "robot_ids": list(robot_ids),
        "evidence_level": "offline_timestamp_aligned_real_rgb_recordings",
        "semantic_perception_claim": False, "actions_executed": False,
    }
