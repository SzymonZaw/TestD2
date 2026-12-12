# SmolVLA fine-tuning route for the SO100 pick-place dataset

## Decision

Do not repair or evaluate `lerobot/smolvla_base` by renaming its processor keys. The local LeRobot 0.4.4 inspection found no state statistics and only three dataset-prefixed action-statistics groups. Upstream LeRobot issue [#4415](https://github.com/huggingface/lerobot/issues/4415) and open PR [#4446](https://github.com/huggingface/lerobot/pull/4446) document the migration defect. PR #4446 explicitly notes that the published artifact is not repaired by runtime key resolution because its observation-state statistics were dropped.

The preferred route is a fine-tuned checkpoint whose policy weights and processor artifacts are produced together by the standard LeRobot training path using the target dataset statistics.

## Dataset and feature mapping

Target dataset: `lerobot/svla_so100_pickplace`, pinned to revision `728583b5eaf9e739a7f119e2def466fa1d552402` (the metadata commit that corrects the SO-arm joint frame to physical degrees). The preflight, training command and post-training processor check all use this exact revision.

Use the documented two-camera rename map:

```json
{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}
```

The dataset's two real camera views remain distinct. Do not duplicate either image to fabricate a third view. Preserve the existing one-empty-camera configuration only where the SmolVLA config requires it, and record it in the resulting checkpoint metadata.

Before training, verify the dataset feature names, six-dimensional state/action order, units, joint convention, task labels, episode count and dataset revision. The current action-semantics audit remains authoritative for unresolved convention/provenance questions; a matching vector shape is not sufficient evidence of equivalent coordinates.

## Training pilot — local GPU, LeRobot 0.4.4

The active Windows environment previously reported LeRobot 0.4.4 and CPU-only PyTorch. The repository now includes a read-only preflight and an explicit-confirmation PowerShell launcher. It deliberately refuses to train unless CUDA is available and the dataset metadata matches the audited SO100 six-channel convention.

First pull the repository and activate the intended LeRobot 0.4.4 environment. Then run:

```powershell
python scripts/smolvla_pilot_preflight.py --dataset-id lerobot/svla_so100_pickplace --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402 --require-cuda
```

The preflight checks:
- installed LeRobot version is exactly 0.4.4;
- CUDA availability and GPU model/VRAM;
- both real dataset camera features;
- six-dimensional state/action features;
- audited action channel order;
- finite dataset min/max/mean/std for state and action;
- non-empty episode metadata.

It does not load model weights or start training. If CUDA is unavailable, stop here; do not run the 450M model training on CPU. The official guide estimates a 20k-step run at roughly four hours on one A100, so hardware capacity matters. For a hosted GPU route, open the repository's [Google Colab pilot notebook](https://colab.research.google.com/github/SzymonZaw/TestD2/blob/main/notebooks/smolvla_so100_pilot.ipynb); it clones LeRobot v0.4.4, performs the same preflight, trains locally in the Colab runtime with batch size 1, verifies the saved processors and offers an optional Google Drive copy. See also the [official SmolVLA guide](https://huggingface.co/docs/lerobot/v0.4.4/smolvla).

If preflight passes, launch the guarded pilot:

```powershell
.\scripts\run_smolvla_pilot.ps1
```

The launcher prints its settings and requires typing `PILOT` before it starts. It runs 100 steps with batch size 1, scales scheduler warmup/decay to the pilot length, saves the final checkpoint, maps top/wrist to camera1/camera2, leaves the third camera slot masked, disables Hub upload and W&B, and never connects to a robot. It refuses to overwrite an existing output directory.

The 100-step run is only a pipeline/serialization smoke test, not a meaningful task-performance evaluation or a recommended final training duration. The run is local; no policy repository ID is supplied and no model is pushed to the Hub.

## Acceptance gates for the fine-tuned checkpoint

1. The output checkpoint includes policy weights, config and both processor pipelines from the same training run.
2. The preprocessor has the exact `observation.state` statistics key and the postprocessor has exact `action` statistics key when their modes are `MEAN_STD`.
3. Run the real integration verifier after training:\n\n   ```powershell\n   python scripts/verify_smolvla_checkpoint.py --checkpoint outputs/train/smolvla-so100-pickplace-pilot-100steps/checkpoints/000100/pretrained_model --dataset-id lerobot/svla_so100_pickplace --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402\n   ```\n\n   It loads the saved processor pipelines (not policy weights), checks that saved state/action mean and standard deviation match the pinned dataset statistics, runs a real state through the preprocessor and a zero normalized action through the postprocessor, and requires both transforms to change the values. A successful result verifies processor transforms and statistics provenance; it does not prove task competence or action-coordinate safety.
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
