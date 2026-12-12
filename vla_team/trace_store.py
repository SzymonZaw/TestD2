"""Compact, privacy-conscious JSONL records for offline VLA inference traces.

Images are represented by shape/dtype/SHA-256, not copied into the trace.
The module has no ML-framework dependency and never executes proposals.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Mapping


def _plain_value(value: Any):
    """Convert scalar/vector metadata to strict JSON-compatible values."""
    if callable(getattr(value, "detach", None)):
        value = value.detach()
    if callable(getattr(value, "cpu", None)):
        value = value.cpu()
    if callable(getattr(value, "tolist", None)):
        value = value.tolist()
    if isinstance(value, Mapping):
        return {str(key): _plain_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain_value(item) for item in value]
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("trace values must be finite")
        return value
    return None


def _image_fingerprint(value: Any) -> dict[str, Any]:
    tensor = value
    if callable(getattr(tensor, "detach", None)):
        tensor = tensor.detach()
    if callable(getattr(tensor, "cpu", None)):
        tensor = tensor.cpu()
    if callable(getattr(tensor, "contiguous", None)):
        tensor = tensor.contiguous()
    array = tensor
    if callable(getattr(array, "numpy", None)):
        array = array.numpy()
    if not callable(getattr(array, "tobytes", None)):
        raise TypeError("image value must expose tensor/array byte representation")
    raw = array.tobytes(order="C")
    shape = getattr(tensor, "shape", getattr(array, "shape", ()))
    dtype = getattr(tensor, "dtype", getattr(array, "dtype", "unknown"))
    return {
        "shape": [int(item) for item in shape],
        "dtype": str(dtype),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "nbytes": len(raw),
    }


def build_smolvla_trace_record(
    *, observation, proposal, frame: Mapping[str, Any], dataset_id: str,
    episode: int, step: int, frame_index: int, checkpoint: str,
    checkpoint_config_class: str, checkpoint_input_features: Mapping[str, Any],
    rename_map: Mapping[str, str], empty_cameras: int, device: str,
    python_version: str, torch_version: str, lerobot_version: str,
    inference_seconds: float, action_audit: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build one trace record without storing raw images or executing actions."""
    if not isinstance(inference_seconds, (int, float)) or not math.isfinite(inference_seconds) or inference_seconds < 0:
        raise ValueError("inference_seconds must be finite and non-negative")
    images = {
        key: _image_fingerprint(value)
        for key, value in frame.items()
        if key.startswith("observation.images.")
    }
    state = {
        key: _plain_value(value)
        for key, value in frame.items()
        if key == "observation.state"
    }
    reference_action = _plain_value(frame.get("action"))
    config_summary = {
        "class": checkpoint_config_class,
        "input_features": checkpoint_input_features,
        "empty_cameras": empty_cameras,
    }
    config_bytes = json.dumps(config_summary, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return {
        "schema_version": "vla-team-trace-0.1",
        "record_type": "offline_vla_inference",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "id": dataset_id,
            "episode": episode,
            "step": step,
            "frame_index": frame_index,
            "instruction": observation.instruction,
            "observation_state": state,
            "image_fingerprints": images,
            "reference_action_from_dataset": reference_action,
            "reference_action_note": "dataset label only; not executed and not the VLA proposal",
        },
        "model": {
            "adapter": "lerobot-smolvla",
            "checkpoint": checkpoint,
            "model_id": proposal.model_id,
            "config_class": checkpoint_config_class,
            "config_fingerprint_sha256": hashlib.sha256(config_bytes).hexdigest(),
            "input_features": checkpoint_input_features,
            "rename_map": dict(rename_map),
            "empty_cameras": empty_cameras,
        },
        "runtime": {
            "device": device,
            "python_version": python_version,
            "torch_version": torch_version,
            "lerobot_version": lerobot_version,
            "inference_seconds": float(inference_seconds),
        },
        "identity": {
            "episode_id": proposal.episode_id,
            "robot_id": proposal.robot_id,
            "step_index": proposal.step_index,
        },
        "action_audit": _plain_value(action_audit) if action_audit is not None else None,
        "proposal": {
            "action": _plain_value(proposal.action),
            "predicted_termination": proposal.predicted_termination,
            "latent_features": _plain_value(proposal.latent_features),
        },
        "execution": {
            "executed": False,
            "physical_robot_connected": False,
            "note": "offline proposal only; no robot connection or action execution",
        },
    }


def append_trace_jsonl(path: str | Path, record: Mapping[str, Any]) -> Path:
    """Append exactly one strict JSON record; create parent directories."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":"))
    with target.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(encoded + "\n")
    return target
