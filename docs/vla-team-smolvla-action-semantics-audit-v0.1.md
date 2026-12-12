# SmolVLA action semantics audit v0.1

## Why this audit exists

A six-element output is not automatically comparable to a six-element LeRobot `action` vector. The smoke report previously exposed only the postprocessed proposal. This audit now preserves both the raw policy output and the output after LeRobot's checkpoint postprocessor, then aligns both with the dataset's named action channels and action statistics.

## Dataset facts

The public `lerobot/svla_so100_pickplace` metadata declares six action and state channels in the same order:

1. `main_shoulder_pan`
2. `main_shoulder_lift`
3. `main_elbow_flex`
4. `main_wrist_flex`
5. `main_wrist_roll`
6. `main_gripper`

The dataset's current metadata revision is `728583b5eaf9e739a7f119e2def466fa1d552402`. Its commit message explicitly says it fixes the SO-arm joint frame from the old convention to physical degrees. The public action statistics at that revision have per-channel minima, maxima, means and standard deviations; the smoke report reads the local `dataset.meta.stats` rather than hardcoding those numbers.

Sources:
- https://huggingface.co/datasets/lerobot/svla_so100_pickplace
- https://huggingface.co/datasets/lerobot/svla_so100_pickplace/commit/728583b5eaf9e739a7f119e2def466fa1d552402
- https://huggingface.co/datasets/lerobot/svla_so100_pickplace/blob/main/meta/stats.json

## SmolVLA processing facts

The SmolVLA configuration declares `ACTION: MEAN_STD`. LeRobot's SmolVLA processor pipeline normalizes inputs before inference and applies an unnormalizer to the policy output. The audit records:
- the action normalization mapping from the loaded checkpoint config;
- postprocessor class and visible step class names;
- action statistics actually loaded by the checkpoint unnormalizer, where exposed by LeRobot;
- a per-stat comparison against the local dataset statistics (min/max/mean/std and quantiles when present), with a (10^{-6}) equality tolerance;
- raw model output values and shape;
- postprocessed proposal values and shape;
- per-channel dataset names, reference value and action min/max/mean/std.

Sources:
- https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/configuration_smolvla.py
- https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/processor_smolvla.py
- https://huggingface.co/docs/lerobot/v0.4.4/en/introduction_processors

## Interpretation rules

- The dataset's six names establish its channel order; they do not prove that a pretrained base model's six output channels have identical physical meaning.
- A postprocessor can undo normalization according to the statistics bundled with the checkpoint. Those statistics are not necessarily the statistics of `svla_so100_pickplace`.
- Matching vector lengths, similar numeric ranges, or small differences do not establish matching units or semantics.
- Do not calculate MAE/MSE, label an output as degrees/radians, or infer task competence until the checkpoint's action-channel semantics and processor statistics are independently verified against this robot/dataset.
- The base checkpoint is not a fine-tuned `svla_so100_pickplace` policy. A plausible-looking action is not evidence that it is suitable for SO-100 control.
- No action is executed. The audit remains offline.

## Run locally

After pulling `main`, rerun the known successful smoke command with `--output` and optionally `--trace-output`. The JSON report now contains an `action_audit` section. The JSONL trace stores the same audit alongside the observation and proposal.

For the two-camera dataset, retain the established rename map and `--empty-cameras 1`. No camera is duplicated.
