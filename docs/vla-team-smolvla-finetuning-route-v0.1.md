# SmolVLA fine-tuning route for the SO100 pick-place dataset

## Decision

Do not repair or evaluate `lerobot/smolvla_base` by renaming its processor keys. The local LeRobot 0.4.4 inspection found no state statistics and only three dataset-prefixed action-statistics groups. Upstream LeRobot issue [#4415](https://github.com/huggingface/lerobot/issues/4415) and open PR [#4446](https://github.com/huggingface/lerobot/pull/4446) document the migration defect. PR #4446 explicitly notes that the published artifact is not repaired by runtime key resolution because its observation-state statistics were dropped.

The preferred route is a fine-tuned checkpoint whose policy weights and processor artifacts are produced together by the standard LeRobot training path using the target dataset statistics.

## Dataset and feature mapping

Target dataset: `lerobot/svla_so100_pickplace`.

Use the documented two-camera rename map:

```json
{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}
```

The dataset's two real camera views remain distinct. Do not duplicate either image to fabricate a third view. Preserve the existing one-empty-camera configuration only where the SmolVLA config requires it, and record it in the resulting checkpoint metadata.

Before training, verify the dataset feature names, six-dimensional state/action order, units, joint convention, task labels, episode count and dataset revision. The current action-semantics audit remains authoritative for unresolved convention/provenance questions; a matching vector shape is not sufficient evidence of equivalent coordinates.

## Training command

The official LeRobot SmolVLA guide documents fine-tuning `lerobot/smolvla_base` on `lerobot/svla_so100_pickplace`, with the camera rename map and checkpoint output. Run this only in a compatible LeRobot environment with a supported GPU and sufficient memory; the current CPU-only Windows environment is suitable for inference diagnostics, not a practical 450M-model fine-tuning run.

Start with a short pilot to validate loading, feature mapping, loss finiteness and checkpoint serialization. Do not treat a short pilot as a task-performance result.

PowerShell example (set an owned Hub repository ID before running):

```powershell
$env:HF_POLICY_REPO = "YOUR_HF_USERNAME/smolvla-so100-pickplace-finetune"
lerobot-train `
  --policy.path=lerobot/smolvla_base `
  --dataset.repo_id=lerobot/svla_so100_pickplace `
  --policy.repo_id=$env:HF_POLICY_REPO `
  --rename_map='{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}' `
  --batch_size=4 `
  --steps=100 `
  --output_dir=outputs/train/smolvla-so100-pickplace-pilot `
  --job_name=smolvla-so100-pickplace-pilot `
  --policy.device=cuda
```

The 100-step run is only a smoke/pilot configuration. After it completes, inspect the saved checkpoint and processors before deciding whether a longer run is justified. The upstream guide's illustrative full run is 20,000 steps with batch size 64 on one A100; those settings are not a recommendation for unknown hardware.

## Acceptance gates for the fine-tuned checkpoint

1. The output checkpoint includes policy weights, config and both processor pipelines from the same training run.
2. The preprocessor has the exact `observation.state` statistics key and the postprocessor has exact `action` statistics key when their modes are `MEAN_STD`.
3. Both processors demonstrably transform known finite tensors (not merely expose keys). Record input/output values and the selected mean/std in an isolated offline verification.
4. The selected statistics have unambiguous dataset provenance; no suffix guessing or arbitrary selection among multiple robot/dataset groups.
5. The checkpoint's dataset revision, feature names/order, camera rename map, robot/action convention, LeRobot version and training configuration are recorded.
6. Only after these gates pass may normalized inference traces be considered for quantitative offline evaluation. Physical execution remains disabled pending separate safety validation.

## Current guard

`LeRobotSmolVLAAdapter.from_pretrained()` now validates the exact canonical state/action keys and fails closed if they are missing. Unit tests cover exact matches, missing state statistics, prefixed action keys and missing processor steps. These tests validate the guard's decision logic; they do not replace integration tests against the actual LeRobot processor implementation.

## Sources

- [LeRobot SmolVLA fine-tuning guide](https://huggingface.co/docs/lerobot/main/smolvla)
- [LeRobot issue #4415](https://github.com/huggingface/lerobot/issues/4415)
- [LeRobot PR #4446](https://github.com/huggingface/lerobot/pull/4446)
- [SmolVLA base checkpoint](https://huggingface.co/lerobot/smolvla_base)
