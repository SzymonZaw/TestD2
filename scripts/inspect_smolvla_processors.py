"""Inspect both LeRobot 0.4.4 SmolVLA processor pipelines without running inference.

Run:
    python scripts/inspect_smolvla_processors.py

The checkpoint may request CUDA even on a CPU-only host. Both serialized
device_processor steps are explicitly overridden to CPU for inspection.
This script is read-only: it does not modify checkpoint files or statistics.
"""
from __future__ import annotations

from lerobot.configs.policies import PreTrainedConfig
from lerobot.policies.factory import make_pre_post_processors
from lerobot.policies.smolvla.configuration_smolvla import SmolVLAConfig


def _enum_value(value):
    return getattr(value, "value", value)


def _print_step(label: str, index: int, step) -> None:
    print(f"\nSTEP {index}: {type(step).__name__}")

    features = getattr(step, "features", None)
    if features is not None:
        print("features:")
        for key, feature in features.items():
            print(
                f"  {key}: type={_enum_value(getattr(feature, 'type', None))}, "
                f"shape={getattr(feature, 'shape', None)}"
            )

    norm_map = getattr(step, "norm_map", None)
    if norm_map is not None:
        print(
            "norm_map:",
            {
                str(_enum_value(key)): str(_enum_value(value))
                for key, value in norm_map.items()
            },
        )

    tensor_stats = getattr(step, "_tensor_stats", None)
    if isinstance(tensor_stats, dict):
        print("_tensor_stats keys:", sorted(str(key) for key in tensor_stats))
    else:
        print("_tensor_stats keys:", tensor_stats)

    stats = getattr(step, "stats", None)
    if isinstance(stats, dict):
        print("stats keys:", sorted(str(key) for key in stats))
        for key, value in stats.items():
            print(f"  stats[{key!r}] type={type(value).__name__}")
    elif stats is not None:
        print("stats:", stats)


def main() -> None:
    checkpoint = "lerobot/smolvla_base"
    device = "cpu"

    config = PreTrainedConfig.from_pretrained(checkpoint)
    if not isinstance(config, SmolVLAConfig):
        raise TypeError(
            f"Expected SmolVLAConfig, got {type(config).__name__}"
        )
    config.device = device

    preprocessor, postprocessor = make_pre_post_processors(
        config,
        checkpoint,
        preprocessor_overrides={"device_processor": {"device": device}},
        postprocessor_overrides={"device_processor": {"device": device}},
    )

    for label, pipeline in (
        ("PREPROCESSOR", preprocessor),
        ("POSTPROCESSOR", postprocessor),
    ):
        print(f"\n========== {label} ==========")
        steps = getattr(pipeline, "steps", None)
        if steps is None:
            raise RuntimeError(
                f"{label} does not expose a 'steps' collection; "
                "inspect the installed LeRobot version before proceeding."
            )
        for index, step in enumerate(steps):
            _print_step(label, index, step)

    print("\nInspection complete. No tensors were transformed and no files changed.")


if __name__ == "__main__":
    main()
