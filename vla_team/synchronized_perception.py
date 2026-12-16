"""Strict ingestion and diagnosis for synchronized physical multi-robot perception.

This path consumes detector outputs computed from real camera frames plus an
independent physical sensor cue per robot. It never reads simulator state or
ground-truth labels. A physical-origin field is provenance supplied by the
capture system, not cryptographic proof that a sensor is physical.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Any, Mapping, Sequence

from .local_fault_diagnosis import diagnose_local_camera_fault

SCHEMA_VERSION = "vla-team-synchronized-perception-0.1"
_FORBIDDEN_KEYS = {
    "ground_truth", "ground_truth_label", "fault_label", "active_fault",
    "fault_injection", "simulator_state", "actual_fault",
}


def _finite_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ValueError(f"{name} must be finite and non-negative")
    return result


def _nonempty(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _reject_ground_truth(value: Any, path: str = "record") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            if isinstance(key, str) and key.lower() in _FORBIDDEN_KEYS:
                raise ValueError(f"{path} contains forbidden ground-truth field {key!r}")
            _reject_ground_truth(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_ground_truth(child, f"{path}[{index}]")


@dataclass(frozen=True)
class SynchronizedPerceptionStep:
    episode_id: str
    step_index: int
    timestamp_s: float
    camera_flags: Mapping[str, bool]
    independent_sensor_cues: Mapping[str, bool]
    max_timestamp_skew_s: float
    frame_refs: Mapping[str, str]
    detector_ids: Mapping[str, str]
    sensor_ids: Mapping[str, str]

    def diagnosis_input(self) -> dict[str, Any]:
        return {
            "step_index": self.step_index,
            "camera_flags": dict(self.camera_flags),
            "independent_range_cues": dict(self.independent_sensor_cues),
        }


def parse_synchronized_step(
    record: Mapping[str, Any],
    robot_ids: Sequence[str],
    *,
    max_timestamp_skew_s: float = 0.05,
) -> SynchronizedPerceptionStep:
    """Validate one synchronized physical-measurement record."""
    _reject_ground_truth(record)
    if not isinstance(record, Mapping):
        raise ValueError("each JSONL record must be an object")
    expected = {"schema_version", "episode_id", "step_index", "timestamp_s", "robots"}
    if set(record) != expected:
        raise ValueError(f"record keys must be exactly {sorted(expected)}")
    if record["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {SCHEMA_VERSION}")
    episode_id = _nonempty(record["episode_id"], "episode_id")
    step = record["step_index"]
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step_index must be a non-negative integer")
    timestamp = _finite_number(record["timestamp_s"], "timestamp_s")
    tolerance = _finite_number(max_timestamp_skew_s, "max_timestamp_skew_s")
    robots = record["robots"]
    ids = tuple(robot_ids)
    if len(ids) < 2 or len(set(ids)) != len(ids) or any(not isinstance(x, str) or not x for x in ids):
        raise ValueError("robot_ids must contain at least two unique non-empty IDs")
    if not isinstance(robots, Mapping) or set(robots) != set(ids):
        raise ValueError("robots must contain exactly the configured robot IDs")

    camera_flags, sensor_cues = {}, {}
    frame_refs, detector_ids, sensor_ids = {}, {}, {}
    all_times = [timestamp]
    for robot in ids:
        item = robots[robot]
        if not isinstance(item, Mapping) or set(item) != {"camera", "independent_sensor"}:
            raise ValueError(f"{robot} must contain camera and independent_sensor records")
        camera, sensor = item["camera"], item["independent_sensor"]
        if not isinstance(camera, Mapping) or set(camera) != {
            "origin", "camera_id", "frame_ref", "frame_sha256", "timestamp_s",
            "detector_id", "hazard_confidence", "confidence_threshold",
        }:
            raise ValueError(f"{robot}.camera has an invalid schema")
        if not isinstance(sensor, Mapping) or set(sensor) != {
            "origin", "sensor_type", "sensor_id", "sample_ref", "timestamp_s",
            "hazard_detected",
        }:
            raise ValueError(f"{robot}.independent_sensor has an invalid schema")
        if camera["origin"] != "physical" or sensor["origin"] != "physical":
            raise ValueError("only physical-origin measurements are accepted by this importer")
        _nonempty(camera["camera_id"], f"{robot}.camera_id")
        frame_ref = _nonempty(camera["frame_ref"], f"{robot}.frame_ref")
        digest = camera["frame_sha256"]
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ValueError(f"{robot}.frame_sha256 must be a 64-character SHA-256 hex digest")
        detector_id = _nonempty(camera["detector_id"], f"{robot}.detector_id")
        confidence = _finite_number(camera["hazard_confidence"], f"{robot}.hazard_confidence")
        threshold = _finite_number(camera["confidence_threshold"], f"{robot}.confidence_threshold")
        if confidence > 1 or threshold > 1:
            raise ValueError("camera confidence and threshold must be in [0, 1]")
        camera_time = _finite_number(camera["timestamp_s"], f"{robot}.camera.timestamp_s")
        _nonempty(sensor["sensor_type"], f"{robot}.sensor_type")
        sensor_id = _nonempty(sensor["sensor_id"], f"{robot}.sensor_id")
        _nonempty(sensor["sample_ref"], f"{robot}.sample_ref")
        sensor_time = _finite_number(sensor["timestamp_s"], f"{robot}.sensor.timestamp_s")
        if type(sensor["hazard_detected"]) is not bool:
            raise ValueError(f"{robot}.sensor.hazard_detected must be bool")
        all_times.extend((camera_time, sensor_time))
        camera_flags[robot] = confidence >= threshold
        sensor_cues[robot] = sensor["hazard_detected"]
        frame_refs[robot] = frame_ref
        detector_ids[robot] = detector_id
        sensor_ids[robot] = sensor_id

    skew = max(all_times) - min(all_times)
    if skew > tolerance:
        raise ValueError(
            f"measurement timestamp skew {skew:.6f}s exceeds tolerance {tolerance:.6f}s"
        )
    return SynchronizedPerceptionStep(
        episode_id, step, timestamp, camera_flags, sensor_cues, skew,
        frame_refs, detector_ids, sensor_ids,
    )


def diagnose_synchronized_records(
    records: Sequence[Mapping[str, Any]],
    robot_ids: Sequence[str],
    *,
    max_timestamp_skew_s: float = 0.05,
    minimum_persistent_steps: int = 3,
) -> dict[str, Any]:
    """Diagnose only from synchronized physical observations, never labels."""
    if not records:
        raise ValueError("at least one synchronized measurement record is required")
    parsed = [
        parse_synchronized_step(r, robot_ids, max_timestamp_skew_s=max_timestamp_skew_s)
        for r in records
    ]
    episode_ids = {item.episode_id for item in parsed}
    if len(episode_ids) != 1:
        raise ValueError("all records must belong to one episode")
    for previous, current in zip(parsed, parsed[1:]):
        if current.step_index != previous.step_index + 1:
            raise ValueError("step_index values must be strictly consecutive")
        if current.timestamp_s <= previous.timestamp_s:
            raise ValueError("timestamps must increase strictly")
    diagnoses = []
    inputs = [item.diagnosis_input() for item in parsed]
    for end in range(len(inputs)):
        window = inputs[max(0, end - minimum_persistent_steps + 1):end + 1]
        diagnosis = diagnose_local_camera_fault(
            window, tuple(robot_ids), minimum_persistent_steps=minimum_persistent_steps
        )
        item = parsed[end]
        diagnoses.append({
            "step_index": item.step_index,
            "timestamp_s": item.timestamp_s,
            "diagnosis_status": diagnosis.diagnosis_status,
            "candidate_faulty_robots": list(diagnosis.candidate_faulty_robots),
            "window_start": diagnosis.window_start,
            "window_end": diagnosis.window_end,
            "steps_observed": diagnosis.steps_observed,
            "explanation": diagnosis.explanation,
            "evidence_source": "physical_rgb_detector_vs_independent_physical_sensor",
            "max_timestamp_skew_s": item.max_timestamp_skew_s,
            "frame_refs": dict(item.frame_refs),
            "detector_ids": dict(item.detector_ids),
            "sensor_ids": dict(item.sensor_ids),
        })
    return {
        "schema_version": "vla-team-physical-diagnosis-0.1",
        "episode_id": parsed[0].episode_id,
        "robot_ids": list(robot_ids),
        "input_records": len(parsed),
        "max_timestamp_skew_s": max(x.max_timestamp_skew_s for x in parsed),
        "diagnoses": diagnoses,
        "limitations": [
            "Physical origin is asserted by the capture record and is not cryptographically attested.",
            "Camera hazard detections are thresholded outputs of the named detector, not semantic ground truth.",
            "The independent sensor is required to distinguish camera misses from absence of a hazard.",
            "A shared sensor failure or common-mode detector failure can remain observationally ambiguous.",
            "This output does not command or actuate a physical robot.",
        ],
    }


def verify_frame_references(
    records: Sequence[Mapping[str, Any]], frame_root: str | Path
) -> dict[str, int]:
    """Verify every referenced RGB frame exists beneath frame_root and matches SHA-256."""
    root = Path(frame_root).resolve()
    verified = 0
    for record_index, record in enumerate(records):
        robots = record.get("robots") if isinstance(record, Mapping) else None
        if not isinstance(robots, Mapping):
            raise ValueError(f"record {record_index}: robots must be an object")
        for robot_id, item in robots.items():
            try:
                camera = item["camera"]
                relative = Path(camera["frame_ref"])
                if relative.is_absolute():
                    raise ValueError("absolute frame paths are not permitted")
                target = (root / relative).resolve()
                if target != root and root not in target.parents:
                    raise ValueError("frame_ref escapes frame_root")
                if not target.is_file():
                    raise ValueError(f"frame file does not exist: {relative}")
                digest = hashlib.sha256(target.read_bytes()).hexdigest()
                if digest.lower() != str(camera["frame_sha256"]).lower():
                    raise ValueError(f"frame SHA-256 mismatch for {robot_id}: {relative}")
                verified += 1
            except (KeyError, TypeError) as exc:
                raise ValueError(f"record {record_index}, robot {robot_id}: invalid frame reference") from exc
    return {"frames_verified": verified, "records_verified": len(records)}


def load_synchronized_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Load strict JSONL physical measurements with useful line-number errors."""
    records = []
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, Mapping):
                raise ValueError(f"{path}:{line_number}: record must be a JSON object")
            records.append(value)
    if not records:
        raise ValueError("input JSONL contains no records")
    return records
