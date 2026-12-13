# Sequential offline SmolVLA trace capture v0.1

## Purpose

Capture a consecutive sequence of real SmolVLA inference proposals from one
episode of a pinned LeRobot dataset. This provides temporal model-output
evidence for later offline analysis. It is a single-policy, single-recorded-arm
experiment; it is not a multi-robot run and does not execute proposals.

## Command

Run in the compatible LeRobot/SmolVLA environment after the checkpoint has
passed the processor-normalization verification gate:

```bash
python -m vla_team.smolvla_sequence \
  --dataset-id lerobot/svla_so100_pickplace \
  --dataset-revision 728583b5eaf9e739a7f119e2def466fa1d552402 \
  --episode 0 --start-step 0 --num-steps 16 \
  --checkpoint /path/to/verified/pretrained_model \
  --rename-map '{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}' \
  --empty-cameras 1 \
  --trace-output results/smolvla-episode-0.jsonl
```

The command:
1. loads exactly the requested dataset revision and episode;
2. validates that the complete requested contiguous range lies inside that episode;
3. loads the checkpoint adapter once and resets its action queue once;
4. calls inference sequentially for each frame, preserving episode and step IDs;
5. appends one strict JSONL record per proposal, including input fingerprints,
   model/config metadata, runtime details, and the separate dataset reference
   action;
6. prints per-step inference timing and a run summary.

The trace is append-only. Use a new output filename for a new run; do not mix
different checkpoints or dataset revisions in one file unless that mixture is
intentional and explicitly tracked.

## Interpretation and limitations

- Each record has `executed=false`; no physical robot is connected.
- Dataset actions are reference labels, not executed actions or guaranteed
  ground truth for the model's intended behavior.
- The script does not compute action error: action channel names, ordering,
  units, temporal alignment, and chunk semantics must first be verified.
- A contiguous sequence is required for temporal analysis, but the model's
  action chunk may itself span future steps; do not treat chunk elements as
  one-step executed controls.
- The trace stores decoded-image fingerprints, not image pixels. It supports
  audit of captured inputs but cannot by itself replay RGB feature extraction
  unless the exact image tensors are separately retained.
- One recorded arm and one episode do not validate correlated multi-robot
  failures, causal diagnosis, detector performance, or safe reconfiguration.
- The 100-step fine-tuning pilot is a compatibility pilot, not evidence of
  task competence. No performance claim follows from successful inference.

After capture, preserve the trace together with the exact checkpoint directory,
dataset revision, environment versions, and the repository commit used to
produce it.
