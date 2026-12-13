# SmolVLA CPU-only preparation and preflight

**Notebook:** [prepare_smolvla_cpu_no_drive.ipynb](../notebooks/prepare_smolvla_cpu_no_drive.ipynb)

## Purpose

This notebook prepares and validates the data/configuration path on CPU when a Colab GPU is unavailable. It does not fine-tune, load policy weights, run policy inference, execute actions, or connect to a robot. It does not use Google Drive.

Pinned inputs:
- Dataset: `lerobot/svla_so100_pickplace`
- Revision: `728583b5eaf9e739a7f119e2def466fa1d552402`
- LeRobot release: `v0.4.4`
- Base policy config: `lerobot/smolvla_base`
- Camera mapping: top -> camera1, wrist -> camera2

## Checks

1. Report Python/PyTorch runtime and continue without CUDA.
2. Install the pinned LeRobot release and SmolVLA extras.
3. Install a mutually compatible CPU stack: PyTorch `2.10.0`, TorchVision `0.25.0`, TorchAudio `2.10.0`, TorchCodec `0.10.0`, plus system FFmpeg. This matches the declared upper bounds in LeRobot `v0.4.4`; PyTorch `2.14.1` is outside that release's supported dependency range.
4. Restart the Colab runtime after installation, then verify the four package versions and import the TorchCodec video decoder.
5. Load the exact pinned dataset revision and inspect feature/statistic keys.
6. Require canonical dataset statistics for `observation.state` and `action`; no suffix matching or guessed aliases are allowed.
7. Read one real frame and check finite six-dimensional state/action vectors and task text.
8. Load only the base policy configuration and check its declared six-dimensional state/action contract and camera slots.
9. Exercise the repository's `build_smolvla_batch` mapper on the real frame.

The notebook intentionally fails closed if the observed dataset metadata or model feature contract differs from these assumptions. In particular, if canonical statistics are absent, do not manufacture a mapping from similarly named keys.

## Acceptance and limitations

A successful run establishes only that the pinned data, metadata, one sample, base configuration, and input mapper pass these preflight checks in that runtime. It does not validate checkpoint processor statistics, learned weights, inference, task success, generalization, correlated failures, or safety.

The selected dataset is SO-100 with six-dimensional joint state/action. It is not compatible with the existing planar MuJoCo bridge, whose state contract is two-dimensional. Do not pad/truncate or remove the bridge's feature gate.

After the CPU preflight passes, the remaining expensive step is fine-tuning. Resume with [the GPU training notebook](../notebooks/train_smolvla_so100_no_drive.ipynb) when a GPU runtime is available. The CPU notebook is not a CPU-training fallback.
