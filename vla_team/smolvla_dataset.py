"""Map LeRobot frames to SmolVLA inputs, allowing masked missing camera slots."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def _feature_type(feature: Any) -> str:
    value = getattr(feature, "type", None)
    return str(getattr(value, "value", value)).lower()


def checkpoint_input_keys(input_features: Mapping[str, Any]) -> tuple[str, ...]:
    if not isinstance(input_features, Mapping) or not input_features:
        raise ValueError("checkpoint config must expose non-empty input_features mapping")
    return tuple(str(key) for key in input_features)


def build_smolvla_batch(
    frame: Mapping[str, Any],
    input_features: Mapping[str, Any],
    rename_map: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Select checkpoint inputs and rename dataset keys.

    SmolVLA can accept fewer real camera views than its configured visual slots:
    missing visual slots are masked by the model when config.empty_cameras > 0.
    Non-visual inputs (notably robot state) remain mandatory. At least one real
    visual input must be present. The caller must configure empty_cameras to match
    the missing-view policy; this function never fabricates or duplicates images.
    """
    if not isinstance(frame, Mapping):
        raise TypeError("dataset frame must be a mapping")
    if not isinstance(input_features, Mapping) or not input_features:
        raise ValueError("input_features must be a non-empty mapping")
    rename_map = dict(rename_map or {})
    if any(not isinstance(k, str) or not isinstance(v, str) or not k or not v
           for k, v in rename_map.items()):
        raise ValueError("rename_map keys and values must be non-empty strings")
    if len(set(rename_map.values())) != len(rename_map):
        raise ValueError("rename_map must not map multiple dataset keys to one checkpoint key")

    result: dict[str, Any] = {}
    for dataset_key, model_key in rename_map.items():
        if dataset_key in frame:
            result[model_key] = frame[dataset_key]

    for key in input_features:
        if key in result:
            continue
        if key in frame:
            result[key] = frame[key]

    visual = [key for key, feature in input_features.items()
              if _feature_type(feature).endswith("visual")]
    non_visual = [key for key in input_features if key not in visual]
    missing_non_visual = [key for key in non_visual if key not in result]
    if missing_non_visual:
        raise ValueError(
            "dataset frame does not provide checkpoint-required non-visual features: "
            + ", ".join(missing_non_visual)
        )
    present_visual = [key for key in visual if key in result]
    if visual and not present_visual:
        raise ValueError("at least one checkpoint-declared visual feature must be present")

    task = frame.get("task")
    if isinstance(task, (list, tuple)) and len(task) == 1:
        task = task[0]
    if not isinstance(task, str) or not task.strip():
        raise ValueError("dataset frame must contain a non-empty task string")
    result["task"] = task
    return result
