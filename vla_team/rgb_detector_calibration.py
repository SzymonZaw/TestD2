"""Episode-disjoint calibration and held-out evaluation for the RGB red-marker baseline.

Annotations are offline-only. This module never feeds labels into the online
perception or diagnosis pipeline.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from .rgb_perception_pipeline import (
    CAPTURE_SCHEMA_VERSION, RedMarkerDetector, _safe_frame_path, _validate_capture_record,
)

ANNOTATION_SCHEMA_VERSION = "vla-team-rgb-annotation-0.1"
SPLIT_SCHEMA_VERSION = "vla-team-rgb-episode-split-0.1"
_LABELS = {"positive", "negative", "uncertain"}
_REQUIRED_FIELDS = {
    "schema_version", "sample_id", "episode_id", "step_index", "timestamp_s",
    "robot_id", "camera_id", "capture_origin", "frame_ref", "frame_sha256", "target_name",
    "dataset_version", "annotation_guideline_version",
    "annotator_labels", "adjudicated_label", "adjudicator_id",
}


def _nonempty(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _safe_path(root: Path, frame_ref: str) -> Path:
    relative = Path(frame_ref)
    if relative.is_absolute():
        raise ValueError("absolute frame_ref paths are not permitted")
    resolved_root = root.resolve()
    target = (resolved_root / relative).resolve()
    if target == resolved_root or resolved_root not in target.parents:
        raise ValueError("frame_ref must resolve to a file below frame_root")
    if not target.is_file():
        raise ValueError(f"annotated frame does not exist: {frame_ref}")
    return target


def create_annotation_template(
    capture_records: Sequence[Mapping[str, Any]],
    robot_ids: Sequence[str],
    frame_root: str | Path,
    *,
    dataset_version: str,
    annotation_guideline_version: str,
    annotator_ids: Sequence[str],
    max_timestamp_skew_s: float = 0.05,
) -> list[dict[str, Any]]:
    """Create deliberately unlabelled, hash-verified rows from physical RGB captures."""
    if not capture_records:
        raise ValueError("capture_records must not be empty")
    if (len(robot_ids) < 2 or any(not isinstance(value, str) or not value.strip()
                                      for value in robot_ids)
            or len(set(robot_ids)) != len(robot_ids)):
        raise ValueError("at least two unique non-empty robot IDs are required")
    if (len(annotator_ids) < 2 or any(not isinstance(value, str) or not value.strip()
                                      for value in annotator_ids)
            or len(set(annotator_ids)) != len(annotator_ids)):
        raise ValueError("at least two unique non-empty annotator IDs are required")
    for value, name in ((dataset_version, "dataset_version"),
                        (annotation_guideline_version, "annotation_guideline_version")):
        _nonempty(value, name)
    for annotator_id in annotator_ids:
        _nonempty(annotator_id, "annotator ID")
    if (isinstance(max_timestamp_skew_s, bool)
            or not isinstance(max_timestamp_skew_s, (int, float))
            or not math.isfinite(float(max_timestamp_skew_s))
            or max_timestamp_skew_s < 0):
        raise ValueError("max_timestamp_skew_s must be finite and non-negative")
    root = Path(frame_root)
    episode_ids = set()
    rows = []
    previous_step = previous_timestamp = None
    for index, record in enumerate(capture_records):
        if not isinstance(record, Mapping):
            raise ValueError(f"capture record {index} must be an object")
        _validate_capture_record(record, robot_ids)
        if record["schema_version"] != CAPTURE_SCHEMA_VERSION:
            raise ValueError(f"capture schema must be {CAPTURE_SCHEMA_VERSION}")
        episode_ids.add(record["episode_id"])
        step = record["step_index"]
        timestamp = float(record["timestamp_s"])
        if previous_step is not None and step != previous_step + 1:
            raise ValueError("capture step indices must be consecutive")
        if previous_timestamp is not None and timestamp <= previous_timestamp:
            raise ValueError("capture timestamps must increase strictly")
        previous_step, previous_timestamp = step, timestamp
        camera_times = []
        for robot_id in robot_ids:
            camera = record["robots"][robot_id]["camera"]
            camera_times.append(float(camera["timestamp_s"]))
            frame_path = _safe_frame_path(root, camera["frame_ref"])
            frame_bytes = frame_path.read_bytes()
            digest = hashlib.sha256(frame_bytes).hexdigest()
            _load_rgb(frame_path)
            identity = "|".join((
                record["episode_id"], str(step), robot_id, camera["camera_id"],
            ))
            sample_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
            rows.append({
                "schema_version": ANNOTATION_SCHEMA_VERSION,
                "sample_id": sample_id,
                "episode_id": record["episode_id"],
                "step_index": step,
                "timestamp_s": float(camera["timestamp_s"]),
                "robot_id": robot_id,
                "camera_id": camera["camera_id"],
                "capture_origin": "physical",
                "frame_ref": camera["frame_ref"],
                "frame_sha256": digest,
                "target_name": "red_marker",
                "dataset_version": dataset_version,
                "annotation_guideline_version": annotation_guideline_version,
                "annotator_labels": {annotator_id: "UNANNOTATED" for annotator_id in annotator_ids},
                "adjudicated_label": "UNANNOTATED",
                "adjudicator_id": None,
            })
        if max(camera_times) - min(camera_times) > max_timestamp_skew_s:
            raise ValueError("camera timestamps exceed max_timestamp_skew_s within a capture step")
    if len(episode_ids) != 1:
        raise ValueError("one annotation template may contain exactly one episode")
    return rows


def validate_annotation(record: Mapping[str, Any]) -> None:
    if not isinstance(record, Mapping) or set(record) != _REQUIRED_FIELDS:
        raise ValueError(f"annotation fields must be exactly {sorted(_REQUIRED_FIELDS)}")
    if record["schema_version"] != ANNOTATION_SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {ANNOTATION_SCHEMA_VERSION}")
    for field in ("sample_id", "episode_id", "robot_id", "camera_id",
                  "frame_ref", "target_name", "dataset_version",
                  "annotation_guideline_version"):
        _nonempty(record[field], field)
    if record["capture_origin"] != "physical":
        raise ValueError("only physical-origin RGB annotations are accepted")
    if record["target_name"] != "red_marker":
        raise ValueError("this calibration tool only supports target_name='red_marker'")
    step = record["step_index"]
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step_index must be a non-negative integer")
    stamp = record["timestamp_s"]
    if (isinstance(stamp, bool) or not isinstance(stamp, (int, float))
            or not math.isfinite(float(stamp)) or stamp < 0):
        raise ValueError("timestamp_s must be finite and non-negative")
    digest = record["frame_sha256"]
    if (not isinstance(digest, str) or len(digest) != 64
            or any(ch not in "0123456789abcdef" for ch in digest)):
        raise ValueError("frame_sha256 must be a lowercase SHA-256 hex digest")
    votes = record["annotator_labels"]
    if not isinstance(votes, Mapping) or len(votes) < 2:
        raise ValueError("annotator_labels must contain at least two independent annotators")
    for annotator, label in votes.items():
        _nonempty(annotator, "annotator ID")
        if not isinstance(label, str) or label not in _LABELS - {"uncertain"}:
            raise ValueError("independent annotator labels must be positive or negative")
    final_label = record["adjudicated_label"]
    if not isinstance(final_label, str) or final_label not in _LABELS:
        raise ValueError("adjudicated_label must be positive, negative or uncertain")
    adjudicator = record["adjudicator_id"]
    distinct_votes = set(votes.values())
    if len(distinct_votes) == 1:
        if final_label != next(iter(distinct_votes)) or adjudicator is not None:
            raise ValueError("agreement rows must preserve the agreed label and have no adjudicator")
    else:
        _nonempty(adjudicator, "adjudicator_id")
        if adjudicator in votes:
            raise ValueError("adjudicator_id must differ from the original annotators")


def validate_split_manifest(
    manifest: Mapping[str, Any], observed_episode_ids: set[str],
) -> dict[str, tuple[str, ...]]:
    if not isinstance(manifest, Mapping) or set(manifest) != {
        "schema_version", "train_episode_ids", "calibration_episode_ids", "test_episode_ids",
    }:
        raise ValueError("split manifest has an invalid field set")
    if manifest["schema_version"] != SPLIT_SCHEMA_VERSION:
        raise ValueError(f"split schema_version must be {SPLIT_SCHEMA_VERSION}")
    result: dict[str, tuple[str, ...]] = {}
    seen: set[str] = set()
    for split in ("train", "calibration", "test"):
        values = manifest[f"{split}_episode_ids"]
        if not isinstance(values, list) or not values:
            raise ValueError(f"{split}_episode_ids must be a non-empty list")
        if any(not isinstance(item, str) or not item.strip() for item in values):
            raise ValueError(f"{split}_episode_ids must contain non-empty strings")
        if len(values) != len(set(values)):
            raise ValueError(f"{split}_episode_ids contains duplicates")
        overlap = seen.intersection(values)
        if overlap:
            raise ValueError(f"episode leakage across splits: {sorted(overlap)}")
        seen.update(values)
        result[split] = tuple(values)
    if seen != observed_episode_ids:
        missing = sorted(observed_episode_ids - seen)
        unknown = sorted(seen - observed_episode_ids)
        raise ValueError(f"split must assign every annotated episode exactly once; missing={missing}, unknown={unknown}")
    return result


def _load_rgb(path: Path):
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required; install requirements.txt") from exc
    try:
        with Image.open(path) as opened:
            image = opened.convert("RGB")
            image.load()
            return image
    except Exception as exc:
        raise ValueError(f"cannot decode annotated frame: {path}") from exc


def _wilson(successes: int, total: int, z: float = 1.959963984540054):
    if total == 0:
        return None
    p = successes / total
    denom = 1.0 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt((p * (1 - p) / total) + z * z / (4 * total * total)) / denom
    return [max(0.0, center - margin), min(1.0, center + margin)]


def _metrics(rows: Sequence[tuple[float, str]], threshold: float) -> dict[str, Any]:
    tp = fp = tn = fn = 0
    for score, label in rows:
        predicted = score >= threshold
        actual = label == "positive"
        if predicted and actual:
            tp += 1
        elif predicted:
            fp += 1
        elif actual:
            fn += 1
        else:
            tn += 1
    positives, negatives = tp + fn, tn + fp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / positives if positives else 0.0
    fpr = fp / negatives if negatives else 0.0
    specificity = tn / negatives if negatives else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    accuracy = (tp + tn) / len(rows) if rows else 0.0
    return {
        "samples": len(rows),
        "positive_samples": positives,
        "negative_samples": negatives,
        "threshold": threshold,
        "confusion_matrix": {"true_positive": tp, "false_positive": fp,
                             "true_negative": tn, "false_negative": fn},
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "false_positive_rate": fpr,
        "specificity": specificity,
        "accuracy": accuracy,
        "balanced_accuracy": ((recall + specificity) / 2) if positives and negatives else None,
        "recall_wilson_95": _wilson(tp, positives),
        "false_positive_rate_wilson_95": _wilson(fp, negatives),
    }


def _choose_threshold(rows: Sequence[tuple[float, str]], max_fpr: float | None) -> tuple[float, dict[str, Any]]:
    if not any(label == "positive" for _, label in rows) or not any(
        label == "negative" for _, label in rows
    ):
        raise ValueError("calibration split must contain both positive and negative adjudicated labels")
    unique = sorted({score for score, _ in rows})
    candidates = {0.0, 1.0, *unique}
    candidates.update((left + right) / 2 for left, right in zip(unique, unique[1:]))
    eligible = []
    for threshold in sorted(candidates):
        metrics = _metrics(rows, threshold)
        if max_fpr is None or metrics["false_positive_rate"] <= max_fpr:
            eligible.append(metrics)
    if not eligible:
        raise ValueError("no threshold satisfies max_fpr on the calibration split")
    # Maximise F1; ties prefer lower FPR, then higher threshold (more conservative).
    best = max(eligible, key=lambda item: (
        item["f1"], -item["false_positive_rate"], item["threshold"],
    ))
    return best["threshold"], best


def calibrate_red_marker_detector(
    annotations: Sequence[Mapping[str, Any]],
    split_manifest: Mapping[str, Any],
    frame_root: str | Path,
    *,
    channel_tolerance: int = 45,
    max_fpr: float | None = None,
    max_timestamp_skew_s: float = 0.05,
) -> dict[str, Any]:
    """Calibrate only on calibration episodes and report a frozen test evaluation."""
    if not annotations:
        raise ValueError("annotation dataset is empty")
    if max_fpr is not None and (
        isinstance(max_fpr, bool) or not isinstance(max_fpr, (int, float))
        or not math.isfinite(float(max_fpr)) or not 0 <= max_fpr <= 1
    ):
        raise ValueError("max_fpr must be None or finite in [0,1]")
    if (isinstance(max_timestamp_skew_s, bool)
            or not isinstance(max_timestamp_skew_s, (int, float))
            or not math.isfinite(float(max_timestamp_skew_s))
            or max_timestamp_skew_s < 0):
        raise ValueError("max_timestamp_skew_s must be finite and non-negative")
    seen_ids, seen_samples = set(), set()
    episode_ids = set()
    dataset_versions, guideline_versions = set(), set()
    prepared = []
    root = Path(frame_root)
    detector = RedMarkerDetector(channel_tolerance=channel_tolerance, minimum_fraction=0.0)
    for index, record in enumerate(annotations):
        validate_annotation(record)
        if record["sample_id"] in seen_ids:
            raise ValueError(f"duplicate sample_id: {record['sample_id']}")
        seen_ids.add(record["sample_id"])
        sample_key = (record["episode_id"], record["step_index"],
                      record["robot_id"], record["camera_id"])
        if sample_key in seen_samples:
            raise ValueError(f"duplicate episode/step/robot/camera annotation: {sample_key}")
        seen_samples.add(sample_key)
        episode_ids.add(record["episode_id"])
        dataset_versions.add(record["dataset_version"])
        guideline_versions.add(record["annotation_guideline_version"])
        path = _safe_path(root, record["frame_ref"])
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != record["frame_sha256"]:
            raise ValueError(f"frame SHA-256 mismatch for sample {record['sample_id']}")
        image = _load_rgb(path)
        score = detector.detect(image)
        prepared.append({
            "sample_id": record["sample_id"],
            "episode_id": record["episode_id"],
            "robot_id": record["robot_id"],
            "camera_id": record["camera_id"],
            "timestamp_s": float(record["timestamp_s"]),
            "image_width": image.width,
            "image_height": image.height,
            "frame_sha256": digest,
            "score": score,
            "label": record["adjudicated_label"],
        })
    if len(dataset_versions) != 1 or len(guideline_versions) != 1:
        raise ValueError("all annotations must use one dataset_version and annotation_guideline_version")
    timestamps_by_step: dict[tuple[str, int], list[float]] = {}
    for item, annotation in zip(prepared, annotations):
        key = (item["episode_id"], annotation["step_index"])
        timestamps_by_step.setdefault(key, []).append(item["timestamp_s"])
    observed_skews = [
        max(values) - min(values) for values in timestamps_by_step.values()
    ]
    if any(skew > max_timestamp_skew_s for skew in observed_skews):
        raise ValueError("annotated RGB timestamps exceed max_timestamp_skew_s within an episode step")
    splits = validate_split_manifest(split_manifest, episode_ids)
    split_by_episode = {
        episode_id: split for split, episode_list in splits.items()
        for episode_id in episode_list
    }
    # The same exact frame must not appear in more than one split.
    digest_splits: dict[str, str] = {}
    for item in prepared:
        split = split_by_episode[item["episode_id"]]
        previous = digest_splits.setdefault(item["frame_sha256"], split)
        if previous != split:
            raise ValueError("identical frame content occurs across data splits")
    split_rows = {
        split: [(item["score"], item["label"]) for item in prepared
                if split_by_episode[item["episode_id"]] == split
                and item["label"] != "uncertain"]
        for split in ("train", "calibration", "test")
    }
    threshold, calibration_metrics = _choose_threshold(split_rows["calibration"], max_fpr)
    test_rows = split_rows["test"]
    if not any(label == "positive" for _, label in test_rows) or not any(
        label == "negative" for _, label in test_rows
    ):
        raise ValueError("test split must contain both positive and negative adjudicated labels")
    calibration_identity = {
        "detector_id": detector.detector_id,
        "channel_tolerance": channel_tolerance,
        "selected_threshold": threshold,
        "calibration_episode_ids": list(splits["calibration"]),
        "dataset_version": next(iter(dataset_versions)),
        "annotation_guideline_version": next(iter(guideline_versions)),
        "calibration_frame_sha256": sorted(
            item["frame_sha256"] for item in prepared
            if split_by_episode[item["episode_id"]] == "calibration"
        ),
        "calibration_metrics": calibration_metrics,
        "max_fpr_constraint": max_fpr,
    }
    calibration_id = "sha256:" + hashlib.sha256(
        json.dumps(calibration_identity, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "schema_version": "vla-team-rgb-detector-calibration-0.1",
        "calibration_id": calibration_id,
        "detector": {
            "detector_id": detector.detector_id,
            "type": "red_marker_pixel_fraction_baseline",
            "channel_tolerance": channel_tolerance,
            "score_semantics": "fraction_of_pixels_within_rgb_channel_tolerance_not_a_probability",
        },
        "calibration_protocol": {
            "split_schema_version": SPLIT_SCHEMA_VERSION,
            "max_timestamp_skew_s": max_timestamp_skew_s,
            "unit_of_split": "episode_id",
            "threshold_objective": "maximum_f1_then_minimum_false_positive_rate_then_higher_threshold",
            "max_fpr_constraint": max_fpr,
            "uncertain_annotations": "excluded_from_threshold_selection_and_binary_metrics_but_counted_in_quality_summary",
        },
        "dataset_summary": {
            "dataset_version": next(iter(dataset_versions)),
            "annotation_guideline_version": next(iter(guideline_versions)),
            "annotated_frames": len(prepared),
            "unique_episodes": len(episode_ids),
            "unique_frame_hashes": len({item["frame_sha256"] for item in prepared}),
            "uncertain_annotations": sum(item["label"] == "uncertain" for item in prepared),
            "split_episode_counts": {split: len(values) for split, values in splits.items()},
            "split_sample_counts": {
                split: sum(split_by_episode[item["episode_id"]] == split for item in prepared)
                for split in splits
            },
            "split_label_counts": {
                split: {
                    label: sum(split_by_episode[item["episode_id"]] == split and item["label"] == label
                               for item in prepared)
                    for label in ("positive", "negative", "uncertain")
                } for split in splits
            },
            "label_counts_by_robot": {
                robot: {label: sum(item["robot_id"] == robot and item["label"] == label
                                   for item in prepared)
                        for label in ("positive", "negative", "uncertain")}
                for robot in sorted({item["robot_id"] for item in prepared})
            },
            "label_counts_by_camera": {
                camera: {label: sum(item["camera_id"] == camera and item["label"] == label
                                    for item in prepared)
                         for label in ("positive", "negative", "uncertain")}
                for camera in sorted({item["camera_id"] for item in prepared})
            },
            "label_counts_by_episode": {
                episode: {label: sum(item["episode_id"] == episode and item["label"] == label
                                     for item in prepared)
                          for label in ("positive", "negative", "uncertain")}
                for episode in sorted(episode_ids)
            },
            "image_dimensions": {
                f"{width}x{height}": sum(
                    item["image_width"] == width and item["image_height"] == height
                    for item in prepared
                )
                for width, height in sorted({
                    (item["image_width"], item["image_height"]) for item in prepared
                })
            },
            "max_observed_step_skew_s": max(observed_skews, default=0.0),
        },
        "selected_threshold": threshold,
        "calibration_metrics": calibration_metrics,
        "held_out_test_metrics": _metrics(test_rows, threshold),
        "training_split": {
            "samples_for_future_model_development": len(split_rows["train"]),
            "note": "The deterministic threshold baseline does not fit model weights on the training split.",
        },
        "per_robot_test_metrics": {
            robot: _metrics([(item["score"], item["label"]) for item in prepared
                             if split_by_episode[item["episode_id"]] == "test"
                             and item["robot_id"] == robot and item["label"] != "uncertain"],
                            threshold)
            for robot in sorted({item["robot_id"] for item in prepared})
            if any(split_by_episode[item["episode_id"]] == "test"
                   and item["robot_id"] == robot and item["label"] != "uncertain"
                   for item in prepared)
        },
        "limitations": [
            "The detector is a red-marker pixel baseline, not a semantic hazard detector.",
            "The score is a pixel fraction and is not a calibrated probability.",
            "Threshold selection uses calibration episodes only; the test split is evaluated once with the frozen threshold.",
            "Episode-disjoint splitting does not establish generalisation to unseen robots, cameras, environments or lighting unless those factors are held out explicitly.",
            "No physical dataset is bundled; metrics are meaningful only when the annotation protocol and data provenance are satisfied.",
        ],
    }


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    records = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: each row must be an object")
            records.append(value)
    if not records:
        raise ValueError(f"{path}: no records found")
    return records


def load_json(path: str | Path) -> dict[str, Any]:
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value
