"""Verify a locally fine-tuned SmolVLA checkpoint's real processor transforms.

This loads only the checkpoint config/processors and one dataset frame. It does
not load policy weights, execute actions, or connect to a robot.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import torch

from lerobot.configs.policies import PreTrainedConfig
from lerobot.policies.factory import make_pre_post_processors

from vla_team.smolvla_dataset import build_smolvla_batch
from vla_team.smolvla_normalization import validate_smolvla_normalization_processors


DATASET_REVISION = "728583b5eaf9e739a7f119e2def466fa1d552402"

RENAME_MAP = {
    "observation.images.top": "observation.images.camera1",
    "observation.images.wrist": "observation.images.camera2",
}


def _plain_tensor(value):
    if not isinstance(value, torch.Tensor):
        value = torch.as_tensor(value)
    return value.detach().to(device="cpu", dtype=torch.float32)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True,
                        help="local path to checkpoints/last/pretrained_model")
    parser.add_argument("--dataset-id", default="lerobot/svla_so100_pickplace")
    parser.add_argument("--dataset-revision", default=DATASET_REVISION)
    args = parser.parse_args(argv)

    checkpoint = Path(args.checkpoint)
    if not checkpoint.is_dir():
        raise SystemExit(f"Checkpoint directory does not exist: {checkpoint}")

    from lerobot.datasets.lerobot_dataset import LeRobotDataset

    config = PreTrainedConfig.from_pretrained(str(checkpoint))
    config.device = "cpu"
    preprocessor, postprocessor = make_pre_post_processors(
        config,
        str(checkpoint),
        preprocessor_overrides={"device_processor": {"device": "cpu"}},
        postprocessor_overrides={"device_processor": {"device": "cpu"}},
    )
    inventory = validate_smolvla_normalization_processors(
        config, preprocessor, postprocessor
    )
    normalizer_steps = [
        step for step in preprocessor.steps
        if type(step).__name__ == "NormalizerProcessorStep"
    ]
    unnormalizer_steps = [
        step for step in postprocessor.steps
        if type(step).__name__ == "UnnormalizerProcessorStep"
    ]
    if len(normalizer_steps) != 1 or len(unnormalizer_steps) != 1:
        raise SystemExit("Expected one state normalizer and one action unnormalizer.")
    normalizer = normalizer_steps[0]
    unnormalizer = unnormalizer_steps[0]

    dataset = LeRobotDataset(args.dataset_id, revision=args.dataset_revision)
    if len(dataset) == 0:
        raise SystemExit("Dataset has no frames.")
    frame = dict(dataset[0])

    # Require the saved checkpoint statistics to be the exact statistics of
    # the pinned training dataset, not merely keys with plausible names.
    def compare_saved_stats(processor, feature):
        saved = getattr(processor, "_tensor_stats", {}).get(feature)
        expected = dataset.meta.stats.get(feature)
        if not isinstance(saved, dict) or not isinstance(expected, dict):
            raise SystemExit(f"Missing exact saved/dataset statistics for {feature!r}.")
        report = {}
        for stat_name in ("mean", "std"):
            if stat_name not in saved or stat_name not in expected:
                raise SystemExit(f"Missing {feature}.{stat_name} statistics.")
            actual = _plain_tensor(saved[stat_name]).reshape(-1)
            reference = _plain_tensor(expected[stat_name]).reshape(-1)
            if actual.shape != reference.shape or not torch.isfinite(actual).all():
                raise SystemExit(f"Invalid saved {feature}.{stat_name} statistics.")
            if not torch.allclose(actual, reference, rtol=1e-5, atol=1e-5):
                delta = float(torch.max(torch.abs(actual - reference)).item())
                raise SystemExit(
                    f"Saved {feature}.{stat_name} does not match the pinned dataset "
                    f"(max_abs_delta={delta})."
                )
            report[stat_name] = {
                "dimension": int(actual.numel()),
                "max_abs_delta": float(torch.max(torch.abs(actual - reference)).item()),
            }
        if bool((_plain_tensor(saved["std"]) <= 0).any()):
            raise SystemExit(f"{feature}.std contains non-positive values.")
        return report

    stats_provenance = {
        "observation.state": compare_saved_stats(normalizer, "observation.state"),
        "action": compare_saved_stats(unnormalizer, "action"),
    }

    raw_batch = build_smolvla_batch(frame, config.input_features, RENAME_MAP)
    raw_state = _plain_tensor(raw_batch["observation.state"])
    processed_batch = preprocessor(raw_batch)
    processed_state = _plain_tensor(processed_batch["observation.state"])
    if not torch.isfinite(processed_state).all():
        raise SystemExit("Preprocessor produced non-finite state values.")
    if torch.allclose(raw_state.reshape(-1), processed_state.reshape(-1)):
        raise SystemExit(
            "Preprocessor did not numerically change observation.state; "
            "normalization transform is not demonstrated."
        )

    normalized_action = torch.zeros((1, 1, 6), dtype=torch.float32)
    restored_action = _plain_tensor(postprocessor(normalized_action))
    if not torch.isfinite(restored_action).all():
        raise SystemExit("Postprocessor produced non-finite action values.")
    if torch.allclose(normalized_action.reshape(-1), restored_action.reshape(-1)):
        raise SystemExit(
            "Postprocessor did not numerically change a zero normalized action; "
            "unnormalization transform is not demonstrated."
        )

    def vector(tensor):
        values = tensor.reshape(-1).tolist()
        if not all(math.isfinite(value) for value in values):
            raise ValueError("non-finite diagnostic value")
        return values

    report = {
        "checkpoint": str(checkpoint.resolve()),
        "dataset_id": args.dataset_id,
        "dataset_revision": args.dataset_revision,
        "device": "cpu",
        "processor_stats_keys": inventory,
        "saved_stats_match_pinned_dataset": stats_provenance,
        "state_input": vector(raw_state),
        "state_after_preprocessor": vector(processed_state),
        "state_transform_changed_values": True,
        "normalized_zero_action": vector(normalized_action),
        "action_after_postprocessor": vector(restored_action),
        "action_transform_changed_values": True,
        "policy_weights_loaded": False,
        "inference_run": False,
        "robot_execution": False,
        "acceptance": "processor transforms and dataset-stat provenance verified; action semantics and task performance still require independent evaluation",
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
