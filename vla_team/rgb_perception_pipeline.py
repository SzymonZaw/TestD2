"""Run a real RGB-frame detector and temporal feature extraction before diagnosis.

The bundled detector is intentionally a red-marker baseline, not a semantic
hazard detector. It evaluates decoded image pixels; it does not infer arbitrary
objects or provide calibrated probabilities. Replace it with a validated
detector implementation for a different hazard domain.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from .diagnosis_evidence import make_diagnosis_evidence
from .image_features import RGBImageFeatureExtractor
from .synchronized_perception import (
    SCHEMA_VERSION,
    diagnose_synchronized_records,
    verify_frame_references,
)

CAPTURE_SCHEMA_VERSION = "vla-team-rgb-capture-0.1"


@dataclass(frozen=True)
class RedMarkerDetector:
    """Pixel-color baseline for a red visual marker.

    The score is the fraction of RGB pixels within the configured per-channel
    tolerance of the target color. It is a heuristic score, not a probability.
    """

    target_rgb: tuple[int, int, int] = (255, 0, 0)
    channel_tolerance: int = 45
    minimum_fraction: float = 0.01
    detector_id: str = "rgb_red_marker_fraction_v0.1"
    calibration_id: str | None = None

    def __post_init__(self) -> None:
        if (len(self.target_rgb) != 3 or any(
            isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 255
            for v in self.target_rgb
        )):
            raise ValueError("target_rgb must contain three integer channels in [0,255]")
        if (isinstance(self.channel_tolerance, bool) or
                not isinstance(self.channel_tolerance, int) or
                not 0 <= self.channel_tolerance <= 255):
            raise ValueError("channel_tolerance must be an integer in [0,255]")
        if (isinstance(self.minimum_fraction, bool) or
                not isinstance(self.minimum_fraction, (int, float)) or
                not math.isfinite(float(self.minimum_fraction)) or
                not 0 <= self.minimum_fraction <= 1):
            raise ValueError("minimum_fraction must be finite and in [0,1]")
        if not isinstance(self.detector_id, str) or not self.detector_id.strip():
            raise ValueError("detector_id must be non-empty")
        if self.calibration_id is not None and (
            not isinstance(self.calibration_id, str) or not self.calibration_id.strip()
        ):
            raise ValueError("calibration_id must be None or a non-empty string")

    def detect(self, image) -> float:
        rgb = image.convert("RGB")
        pixels = list(rgb.getdata())
        if not pixels:
            raise ValueError("decoded RGB image contains no pixels")
        tr, tg, tb = self.target_rgb
        matched = sum(
            abs(r - tr) <= self.channel_tolerance
            and abs(g - tg) <= self.channel_tolerance
            and abs(b - tb) <= self.channel_tolerance
            for r, g, b in pixels
        )
        return matched / len(pixels)


def _safe_frame_path(frame_root: Path, frame_ref: str) -> Path:
    relative = Path(frame_ref)
    if relative.is_absolute():
        raise ValueError("absolute frame paths are not permitted")
    root = frame_root.resolve()
    target = (root / relative).resolve()
    if target != root and root not in target.parents:
        raise ValueError("frame_ref escapes frame_root")
    if not target.is_file():
        raise ValueError(f"frame file does not exist: {frame_ref}")
    return target


def _validate_capture_record(record: Mapping[str, Any], robot_ids: Sequence[str]) -> None:
    expected = {"schema_version", "episode_id", "step_index", "timestamp_s", "robots"}
    if set(record) != expected:
        raise ValueError(f"capture record keys must be exactly {sorted(expected)}")
    if record["schema_version"] != CAPTURE_SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {CAPTURE_SCHEMA_VERSION}")
    if not isinstance(record["episode_id"], str) or not record["episode_id"].strip():
        raise ValueError("episode_id must be non-empty")
    step = record["step_index"]
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step_index must be a non-negative integer")
    timestamp = record["timestamp_s"]
    if (isinstance(timestamp, bool) or not isinstance(timestamp, (int, float))
            or not math.isfinite(float(timestamp)) or timestamp < 0):
        raise ValueError("timestamp_s must be finite and non-negative")
    robots = record["robots"]
    if not isinstance(robots, Mapping) or set(robots) != set(robot_ids):
        raise ValueError("robots must contain exactly the configured robot IDs")
    for robot_id in robot_ids:
        item = robots[robot_id]
        if not isinstance(item, Mapping) or set(item) != {"camera", "independent_sensor"}:
            raise ValueError(f"{robot_id} must contain camera and independent_sensor")
        camera, sensor = item["camera"], item["independent_sensor"]
        if not isinstance(camera, Mapping) or set(camera) != {
            "origin", "camera_id", "frame_ref", "timestamp_s",
        }:
            raise ValueError(f"{robot_id}.camera has an invalid capture schema")
        if camera["origin"] != "physical":
            raise ValueError("only physical-origin camera captures are accepted")
        for key in ("camera_id", "frame_ref"):
            if not isinstance(camera[key], str) or not camera[key].strip():
                raise ValueError(f"{robot_id}.camera.{key} must be non-empty")
        if not isinstance(sensor, Mapping) or set(sensor) != {
            "origin", "sensor_type", "sensor_id", "sample_ref", "timestamp_s",
            "hazard_detected",
        }:
            raise ValueError(f"{robot_id}.independent_sensor has an invalid schema")
        if sensor["origin"] != "physical":
            raise ValueError("only physical-origin independent sensor records are accepted")
        for key in ("sensor_type", "sensor_id", "sample_ref"):
            if not isinstance(sensor[key], str) or not sensor[key].strip():
                raise ValueError(f"{robot_id}.independent_sensor.{key} must be non-empty")
        if type(sensor["hazard_detected"]) is not bool:
            raise ValueError(f"{robot_id}.independent_sensor.hazard_detected must be bool")
        for name, value in (("camera.timestamp_s", camera["timestamp_s"]),
                            ("sensor.timestamp_s", sensor["timestamp_s"])):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(float(value)) or value < 0):
                raise ValueError(f"{robot_id}.{name} must be finite and non-negative")


def run_rgb_perception_pipeline(
    records: Sequence[Mapping[str, Any]],
    robot_ids: Sequence[str],
    frame_root: str | Path,
    *,
    detector: RedMarkerDetector | None = None,
    max_timestamp_skew_s: float = 0.05,
    minimum_persistent_steps: int = 3,
) -> dict[str, Any]:
    """Decode RGB frames, detect marker pixels, extract temporal features, diagnose."""
    if len(robot_ids) < 2 or len(set(robot_ids)) != len(robot_ids):
        raise ValueError("at least two unique robot IDs are required")
    if not records:
        raise ValueError("at least one capture record is required")
    detector = detector or RedMarkerDetector()
    root = Path(frame_root)
    extractor = RGBImageFeatureExtractor(grid_size=4)
    previous_features: dict[str, tuple[float, ...]] = {}
    derived_records: list[dict[str, Any]] = []
    temporal_rows: list[dict[str, Any]] = []
    episode_ids = set()
    previous_step = None
    previous_time = None

    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required to decode RGB frames; install project requirements") from exc

    for index, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise ValueError(f"capture record {index} must be an object")
        _validate_capture_record(record, robot_ids)
        episode_ids.add(record["episode_id"])
        step = record["step_index"]
        stamp = float(record["timestamp_s"])
        if previous_step is not None and step != previous_step + 1:
            raise ValueError("capture step_index values must be strictly consecutive")
        if previous_time is not None and stamp <= previous_time:
            raise ValueError("capture timestamps must increase strictly")
        previous_step, previous_time = step, stamp
        generated_robots = {}
        temporal_by_robot = {}
        for robot_id in robot_ids:
            source = record["robots"][robot_id]
            camera, sensor = source["camera"], source["independent_sensor"]
            frame_path = _safe_frame_path(root, camera["frame_ref"])
            frame_bytes = frame_path.read_bytes()
            digest = hashlib.sha256(frame_bytes).hexdigest()
            try:
                with Image.open(frame_path) as opened:
                    image = opened.convert("RGB")
                    image.load()
            except Exception as exc:
                raise ValueError(f"cannot decode RGB frame for {robot_id}: {camera['frame_ref']}") from exc
            score = detector.detect(image)
            features = extractor.extract(image)
            prior = previous_features.get(robot_id)
            temporal_delta = None if prior is None else sum(
                abs(a - b) for a, b in zip(features, prior)
            ) / len(features)
            previous_features[robot_id] = features
            temporal_by_robot[robot_id] = {
                "feature_extractor_id": extractor.feature_extractor_id,
                "feature_dimension": len(features),
                "temporal_feature_delta_l1": temporal_delta,
            }
            generated_robots[robot_id] = {
                "camera": {
                    "origin": "physical",
                    "camera_id": camera["camera_id"],
                    "frame_ref": camera["frame_ref"],
                    "frame_sha256": digest,
                    "timestamp_s": camera["timestamp_s"],
                    "detector_id": detector.detector_id,
                    "hazard_confidence": score,
                    "confidence_threshold": detector.minimum_fraction,
                },
                "independent_sensor": dict(sensor),
            }
        derived_records.append({
            "schema_version": SCHEMA_VERSION,
            "episode_id": record["episode_id"],
            "step_index": step,
            "timestamp_s": stamp,
            "robots": generated_robots,
        })
        temporal_rows.append({
            "step_index": step,
            "timestamp_s": stamp,
            "robots": temporal_by_robot,
        })
    if len(episode_ids) != 1:
        raise ValueError("all capture records must belong to one episode")

    frame_verification = verify_frame_references(derived_records, root)
    diagnosis = diagnose_synchronized_records(
        derived_records, robot_ids,
        max_timestamp_skew_s=max_timestamp_skew_s,
        minimum_persistent_steps=minimum_persistent_steps,
    )
    diagnosis_evidence = []
    for item in diagnosis["diagnoses"]:
        valid_window = item["window_start"] >= 0 and item["window_end"] >= item["window_start"]
        diagnosis_evidence.append(make_diagnosis_evidence(
            robot_ids=tuple(robot_ids),
            episode_id=diagnosis["episode_id"],
            step_index=item["step_index"],
            timestamp_s=item["timestamp_s"],
            diagnosis_status=item["diagnosis_status"],
            candidate_faulty_robots=tuple(item["candidate_faulty_robots"]),
            evidence_source=item["evidence_source"],
            window_start_step=item["window_start"] if valid_window else None,
            window_end_step=item["window_end"] if valid_window else None,
            observations_in_window=item["steps_observed"] if valid_window else 0,
        ))
    return {
        "schema_version": "vla-team-rgb-perception-pipeline-0.1",
        "episode_id": diagnosis["episode_id"],
        "detector": {
            "detector_id": detector.detector_id,
            "calibration_id": detector.calibration_id,
            "type": "deterministic_rgb_color_region_baseline",
            "target_rgb": list(detector.target_rgb),
            "channel_tolerance": detector.channel_tolerance,
            "minimum_fraction_threshold": detector.minimum_fraction,
            "score_semantics": "fraction_of_pixels_within_rgb_channel_tolerance_not_a_probability",
        },
        "feature_extractor": extractor.feature_extractor_id,
        "frame_verification": frame_verification,
        "diagnosis": diagnosis,
        "diagnosis_evidence_schema": "vla-team-diagnosis-evidence-0.1",
        "diagnosis_evidence": diagnosis_evidence,
        "temporal_features": temporal_rows,
        "limitations": [
            "The bundled detector detects a configured red visual marker only; it is not a semantic object or hazard detector.",
            "The detector score is a pixel fraction, not a calibrated probability.",
            "Temporal RGB feature deltas are logged as descriptive features and do not independently establish a fault.",
            "Physical-origin metadata is caller asserted and is not hardware attestation.",
            "Independent sensor cues are consumed from capture records and are not independently validated by this software.",
            "No VLA inference, robot command, actuator write, or physical safety guarantee is provided.",
        ],
    }
