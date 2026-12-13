# RGB temporal-perception dataset pilot v0.1

**Status:** implementation added; the pinned LeRobot dataset pipeline has not yet been run in this repository's CI or on Colab. No empirical result is claimed.

## Purpose

`scripts/build_temporal_perception_dataset.py` extracts frame features from the pinned
`lerobot/svla_so100_pickplace` dataset revision
`728583b5eaf9e739a7f119e2def466fa1d552402`. It uses the two audited cameras:

- `observation.images.top` → `top`
- `observation.images.wrist` → `wrist`

The script resizes RGB frames to 64×64 with bilinear interpolation before
applying `RGBImageFeatureExtractor(grid_size=4)`, and uses the existing
`TemporalPerceptionProfile`. The resize policy is included in the extractor
identity and manifest. It does not load SmolVLA weights, use reference
actions, connect to a simulator or robot, or execute commands.

## Reproducible command

Run from the repository root in an environment with the pinned LeRobot version,
the dataset dependencies, NumPy and Pillow installed:

```bash
python scripts/build_temporal_perception_dataset.py \
  --dataset-id lerobot/svla_so100_pickplace \
  --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402 \
  --seed 2026 \
  --output-dir results/temporal-perception-rgb-pilot
```

The dataset ID and revision are intentionally pinned; a different dataset
requires a new protocol revision and explicit camera/schema audit.

## Episode-disjoint protocol

Episode IDs are deterministically shuffled from the supplied seed and assigned
to three disjoint groups:

1. `training_nominal`: nominal transitions only; fits robust feature and
   first-difference distributions.
2. `calibration`: nominal transitions only for threshold selection. A
   conservative empirical threshold is selected to allow no more than
   `floor(target_FPR × n_calibration)` calibration false alarms.
3. `test`: nominal plus each controlled corruption. No test episode contributes
   to fitting or threshold calibration.

Only episodes with at least one consecutive frame transition are eligible.
A temporal gap inside an episode is rejected rather than bridged. At least four
eligible episodes are required (two training, one calibration, one test).
Splits are by whole episode, never by frame.

## Controlled corruptions

Each corruption is applied to the current frame; the previous frame remains
nominal so the test probes the response to an abrupt visual perturbation:

- brightness reduced to 35%;
- contrast reduced to 25%;
- Gaussian blur (radius 3);
- centered black occlusion covering approximately one quarter of image area;
- red-channel dropout;
- blackout of the lexicographically first camera ID (`top`).

These are deterministic image perturbations, not labels of semantic perception
failure. The benchmark cannot establish whether the VLA misunderstood an
object, instruction, affordance or scene relation.

## Outputs

- `perception_samples.jsonl`: one record per episode/step/split/condition,
  including feature vectors, nominal previous-frame features, score and label.
- `manifest.json`: pinned dataset revision, seed, episode-to-split registry,
  camera mapping, feature extractor ID, corruption policy, threshold, grouped
  held-out metrics and explicit limitations.

The JSONL stores features rather than source images. Ground-truth corruption
labels are offline evaluation metadata and are never passed to profile fitting
or score computation.

## Metrics and interpretation

The held-out report groups results by corruption condition and includes
TP/FP/TN/FN, TPR, FPR and precision. Nominal test rows estimate held-out false
alarms; corrupted test rows estimate detection of the specific synthetic
perturbation. The threshold is calibrated on nominal calibration episodes only.
A single dataset and seed are a pilot, not statistical evidence. Follow-up work
must use multiple seeds, confidence intervals, a frozen pretrained visual
encoder baseline, and labelled task-relevant perception failures.

## Limitations

- handcrafted RGB moments and spatial cell means; no semantic encoder;
- synthetic perturbations do not represent the full distribution of real
  perception failures;
- one dataset stream, not a multi-robot or correlated-failure experiment;
- no VLA inference, action proposals, execution, simulator, or safety claim;
- output quality and empirical performance remain unverified until the script
  is run against the pinned dataset.
