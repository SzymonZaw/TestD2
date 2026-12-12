"""Fail-closed validation for SmolVLA normalization processor artifacts."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


class SmolVLANormalizationError(RuntimeError):
    """Raised when a configured normalization has no exact statistics key."""


def _normalization_enabled(config: Any, feature_type: str) -> bool:
    mapping = getattr(config, "normalization_mapping", None)
    if not isinstance(mapping, Mapping):
        # SmolVLA's documented/default mapping is MEAN_STD for state and action.
        return feature_type in {"STATE", "ACTION"}
    value = mapping.get(feature_type)
    if value is None:
        value = next(
            (v for k, v in mapping.items()
             if str(getattr(k, "name", k)).upper() == feature_type),
            None,
        )
    if value is None:
        return False
    return str(getattr(value, "name", value)).upper().endswith("MEAN_STD")


def _stats_keys(pipeline: Any, step_name: str) -> set[str]:
    steps = getattr(pipeline, "steps", ())
    for step in steps:
        if type(step).__name__ == step_name:
            stats = getattr(step, "_tensor_stats", None)
            if isinstance(stats, Mapping):
                return {str(key) for key in stats}
            return set()
    return set()


def validate_smolvla_normalization_processors(
    config: Any, preprocessor: Any, postprocessor: Any
) -> dict[str, list[str]]:
    """Require exact canonical state/action stats keys before inference.

    No suffix matching or dataset selection is attempted. This deliberately
    rejects ambiguous or incomplete processor artifacts instead of allowing
    LeRobot's silent pass-through behavior.
    """
    required: list[tuple[str, str, Any, str]] = []
    if _normalization_enabled(config, "STATE"):
        required.append((
            "observation.state", "NormalizerProcessorStep", preprocessor, "preprocessor"
        ))
    if _normalization_enabled(config, "ACTION"):
        required.append((
            "action", "UnnormalizerProcessorStep", postprocessor, "postprocessor"
        ))

    inventory: dict[str, list[str]] = {}
    missing: list[str] = []
    for key, step_name, pipeline, label in required:
        keys = _stats_keys(pipeline, step_name)
        inventory[label] = sorted(keys)
        if key not in keys:
            missing.append(
                f"{label} requires exact statistics key {key!r}; "
                f"{step_name} contains {sorted(keys)!r}"
            )
    if missing:
        details = "\n".join(f"- {item}" for item in missing)
        raise SmolVLANormalizationError(
            "SmolVLA normalization is incomplete; inference is blocked. "
            "Use a checkpoint whose saved processor statistics match its "
            "declared features, or fine-tune with the intended dataset so "
            "LeRobot saves matching processor artifacts.\n" + details
        )
    return inventory
