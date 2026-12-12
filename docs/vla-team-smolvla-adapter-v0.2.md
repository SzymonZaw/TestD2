# SmolVLA adapter — dataset contract hardening v0.2

## What changed

- Dataset frame mapping selects only checkpoint-declared input features and preserves task text.
- Explicit camera rename mapping is supported (dataset key -> checkpoint key), matching official SmolVLA guidance.
- Missing required state/camera features fail before inference with an actionable error.
- The smoke CLI supports selecting a frame offset within an episode, writing a JSON report, and reporting checkpoint feature shapes, runtime versions and device.
- Inference is wrapped in `torch.inference_mode()`; the adapter returns a proposal only and never executes it.

## Usage

Install a compatible LeRobot environment and SmolVLA dependencies:

```bash
pip install "lerobot[smolvla]"
```

Example with camera-name mapping:

```bash
python -m vla_team.smolvla_smoke \
  --dataset-id lerobot/svla_so100_pickplace \
  --episode 0 --step 0 \
  --checkpoint lerobot/smolvla_base \
  --rename-map '{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}' \
  --output results/smolvla-smoke.json
```

Required inputs are read from the loaded checkpoint config. Only declared model features and task text are passed to the processor. This avoids silently assuming arbitrary dataset columns match the checkpoint.

## Validation status

Unit tests cover feature selection, camera renaming, missing-feature rejection and task validation. They use synthetic frame objects.

**A real checkpoint inference has not been run by GitHub CI or this change.** It requires installing PyTorch/LeRobot, downloading checkpoint and dataset, and executing the opt-in command. No claim of successful real inference or LIBERO compatibility is made until that command completes and its JSON report is inspected.

## Upstream compatibility

Official documentation describes camera-name remapping via `--rename_map` and installation via `pip install "lerobot[smolvla]"`. LeRobot's API can change; record the exact LeRobot package/version and checkpoint identifier with each experiment:
- https://huggingface.co/docs/lerobot/smolvla
- https://huggingface.co/lerobot/smolvla_base
