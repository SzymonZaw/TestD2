# SmolVLA checkpoint selection gate for the MuJoCo proposal experiment

**Status:** selection protocol; no checkpoint has been selected or validated.
**Scope:** proposal-only inference in the planar MuJoCo experiment. VLA actions are never sent to actuators.

## Decision

Do not choose a checkpoint by model name, popularity, or availability alone. The MuJoCo bridge has an intentionally strict input contract. A candidate is eligible only after its immutable revision and processor artifacts pass the checks below in the same pinned LeRobot environment used for inference.

The public `lerobot/smolvla_base` checkpoint is a useful initialization/reference candidate, not an approved experiment checkpoint. The processor audit previously performed in this project found no exact canonical `observation.state` and `action` statistics keys, and the checkpoint has not been demonstrated to satisfy the bridge's 2-D state contract. The adapter should therefore be expected to reject it unless a fresh, revision-pinned audit proves otherwise.

The earlier 100-step pilot checkpoint was stored in a Google Drive location that is not part of this workflow. It is not assumed to be available, and this protocol does not require Google Drive.

## Candidate policy

1. **Baseline/reference:** inspect the public base checkpoint at a pinned revision. Record its declared input/output features and processor statistics. Do not bypass failed checks.
2. **Experiment candidate:** fine-tune or export a SmolVLA checkpoint specifically for the MuJoCo observation contract, then publish the resulting checkpoint and processor artifacts to a Hugging Face Hub repository (or provide a local checkpoint directory). Keep the exact revision immutable for the run.
3. **Replication candidate:** only after candidate 2 passes, decide whether robot B uses the same checkpoint (paired same-model comparison) or a separately trained checkpoint (between-checkpoint replication). Two runtime instances loaded from one checkpoint are not independent checkpoint replication.

## Mandatory compatibility gate

For each candidate, archive a machine-readable preflight report containing:

- repository ID or local path and immutable revision/commit;
- LeRobot, Transformers, PyTorch and MuJoCo versions;
- policy class is SmolVLA;
- exactly one state input feature, with exact shape `(2,)` matching the simulator's planar `(x, y)` observation;
- at least one declared visual input feature and an explicit mapping from the rendered RGB image;
- exact canonical `observation.state` statistics in the preprocessor when state mean/std normalization is enabled;
- exact canonical `action` statistics in the postprocessor when action mean/std unnormalization is enabled;
- successful model load and one proposal-only inference on a rendered observation;
- finite raw and postprocessed action values and recorded action shape.

No suffix-based stats lookup, inferred feature mapping, padding, truncation, duplicated camera frames, or fabricated statistics are allowed. A failed gate means **not eligible**; do not silently downgrade the checks.

## Experiment interpretation

- One RGB camera is supplied to the declared visual slot; any other declared camera slots are masked, not synthesized.
- The simulator state is a two-value planar position. It is not a real robot's joint/proprioceptive state.
- SmolVLA output is an action chunk, while the supervisor emits discrete hold/advance/stop decisions. The current experiment compares proposal presence with supervisor stops; it does not claim semantic equivalence or action-level override correctness.
- Proposals are logged only. No proposal is executed.
- Rendered RGB requires a working MuJoCo OpenGL context. A headless geometric proxy is not acceptable as VLA image input.
- Same-checkpoint A/B runs test two adapter instances under shared weights, not model diversity or independent checkpoint replication.

## What is needed to run

No Google Drive access is needed. The experiment can load a public or private Hugging Face checkpoint directly, or a local directory. For a private Hub repository, provide a Hugging Face token through the runtime's secret manager; never commit the token.

Once a candidate has been selected and published, run:

```bash
python scripts/run_mujoco_smolvla_proposals.py \
  --checkpoint-a OWNER/REPO \
  --checkpoint-b OWNER/REPO \
  --fault shared --steps 24
```

For reproducibility, resolve each Hub repository to a commit/revision before running and record it with the outputs. Do not use a moving `main` revision as the only provenance.

## Current status

- [x] Proposal-only MuJoCo bridge implemented.
- [x] Strict 2-D state feature gate implemented.
- [x] Strict canonical normalization gate implemented.
- [x] Latest Python tests and checks passed for commit `78bf11d0a337f75f8cf6658f420eeeec95cd7ec5`.
- [ ] Select a candidate checkpoint.
- [ ] Pin its immutable revision and archive preflight metadata.
- [ ] Pass the full normalization and rendered-image inference gate.
- [ ] Run and inspect proposal/supervisor artifacts.

No real SmolVLA inference result is claimed until all unchecked steps are complete.
