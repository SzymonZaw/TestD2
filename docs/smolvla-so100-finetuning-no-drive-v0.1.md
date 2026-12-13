# Drive-free SmolVLA SO-100 fine-tuning

**Notebook:** [train_smolvla_so100_no_drive.ipynb](../notebooks/train_smolvla_so100_no_drive.ipynb)

## Chosen training path

The first checkpoint candidate is a fine-tuned SmolVLA policy for the real SO-100 feature contract, initialized from `lerobot/smolvla_base` and trained on the public, immutable dataset revision:

- Dataset: `lerobot/svla_so100_pickplace`
- Revision: `728583b5eaf9e739a7f119e2def466fa1d552402`
- Dataset: 50 episodes, 2 cameras, 19,631 frames.
- State and action: six-dimensional SO-100 joint vectors.
- Camera rename map: `observation.images.top -> observation.images.camera1`, `observation.images.wrist -> observation.images.camera2`.

The official SmolVLA documentation recommends fine-tuning the base model on task-specific data and gives this dataset as a reference. It describes 20,000 training steps and approximately four hours on one A100 as a reference workload, not a guarantee for other hardware. The notebook defaults to a shorter 2,000-step pilot so that the setup can be tested before committing to a longer run.

## Run without Google Drive

1. Open the notebook in Google Colab.
2. Select a GPU runtime.
3. Add a Colab Secret named `HF_TOKEN` with permission to create private model repositories and upload model files.
4. Run all cells in order. The notebook clones LeRobot v0.4.4, installs SmolVLA dependencies, fine-tunes on the pinned dataset revision, verifies the saved processor transforms and statistics, then uploads the exported checkpoint to a **private** Hugging Face model repository.
5. Record the printed Hub repository ID and commit SHA. These identify the checkpoint artifact.

No Google Drive mount, Drive file, GitHub token, or private key in source code is required. The notebook does not commit model weights to this GitHub repository.

## Acceptance checks

The notebook's final verifier checks that the saved preprocessor has exact canonical `observation.state` statistics and the postprocessor has exact canonical `action` statistics, and compares their mean/std values against the pinned training dataset metadata. It also checks that the state and action transforms actually change the test values.

Passing this check verifies processor artifacts and dataset-stat provenance only. It does not prove task success, generalization, calibrated uncertainty, perception correctness, or safe control. A held-out evaluation set and independently annotated outcomes are still required.

## Important interface mismatch

The selected dataset describes an SO-100 robot with six-dimensional joint state and action vectors. The current MuJoCo proposal bridge supplies a two-dimensional planar position and deliberately requires exact shape `(2,)`. The new SO-100 checkpoint is therefore **not compatible with that bridge**. Do not remove the strict feature gate or pad/truncate the vectors.

Next integration must use either:
- a MuJoCo SO-100 arm model exposing the same six joint-state features and action semantics, or
- a real SO-100 observation adapter (proposal-only initially).

The current 2-D two-robot simulator remains useful for diagnosis/supervisor experiments, but it is not an SO-100 embodiment. Training on the public SO-100 dataset does not create two-robot data or demonstrate correlated perception failures.

## Current execution status

The notebook and protocol are committed, but no GPU training has been run from this repository session. No checkpoint ID, Hub commit, training loss, or task-performance result is claimed until the notebook is executed successfully and its outputs are reviewed.
