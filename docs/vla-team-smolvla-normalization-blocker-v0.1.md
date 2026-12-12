# SmolVLA normalization blocker v0.1

## Status

**Blocked for quantitative action evaluation.** The real CPU inference run is reproducible, but the published `lerobot/smolvla_base` processor artifacts do not provide a verified, unambiguous normalization path for this setup.

No action from this checkpoint is to be interpreted as a physical SO-100 command or compared numerically with the current dataset labels until this blocker is resolved.

## Local evidence

The local LeRobot 0.4.4 inspection established:

- The checkpoint config maps `ACTION` and `STATE` to `MEAN_STD`.
- The postprocessor's `UnnormalizerProcessorStep` has only these statistics keys:
  - `so100-blue.buffer.action`
  - `so100-red.buffer.action`
  - `so100.buffer.action`
- The runtime `_normalize_action` calls `_apply_transform` with the canonical key `action`.
- The inspected implementation returns the tensor unchanged when the exact key is absent from `_tensor_stats`.
- Consequently, the current postprocessor returns the raw action tensor unchanged. The previous smoke audit observed identical raw and postprocessed values, which is consistent with this mechanism.

The local preprocessor state-statistics inventory must also be checked explicitly before any further quantitative inference. The upstream investigation of the published checkpoint reports that its migrated processor artifacts contain action statistics only and omit observation-state statistics.

## Reproducible local inspection command

The repository includes `scripts/inspect_smolvla_processors.py`. Run it from the repository root in the LeRobot 0.4.4 environment:

```powershell
python scripts/inspect_smolvla_processors.py
```

The script loads the checkpoint configuration through `PreTrainedConfig`, verifies that it resolves to `SmolVLAConfig`, and overrides the serialized `device_processor` to CPU in **both** the preprocessor and postprocessor. This avoids the common failure where the host falls back to CPU but a serialized pipeline step still requests CUDA. It reports feature metadata, normalization maps, and the exact tensor-statistics keys for every step. It does not run inference, alter checkpoint files, select statistics, or transform tensors.

The inspection output is still required before making a claim about the local state normalizer. In particular, do not infer missing state statistics solely from the upstream report: record the actual local preprocessor keys. For the postprocessor, verify whether the canonical key `action` exists; prefixed alternatives are not interchangeable without explicit, unambiguous provenance.

## Upstream evidence

LeRobot issue [#4415](https://github.com/huggingface/lerobot/issues/4415) documents this same failure mode for `lerobot/smolvla_base`:

- dataset-prefixed action-stat keys do not match the runtime feature key `action`;
- the migration also dropped observation-state statistics;
- the processor silently passes tensors through instead of reporting the missing statistics.

LeRobot PR [#4446](https://github.com/huggingface/lerobot/pull/4446) proposes a fail-loud resolution and migration fix. At the time of this audit it is **open, not merged**, and the PR itself notes that the already-published `lerobot/smolvla_base` artifact is not repaired merely by changing runtime key resolution. The missing observation statistics cannot be recreated from the remaining processor files.

The PR deliberately rejects ambiguous multi-dataset matches instead of choosing one of `so100`, `so100-red`, or `so100-blue` arbitrarily. This is the correct safety property for our research adapter.

## Why we do not apply a quick workaround

We will not:

- choose one prefixed action-statistics group by its name alone;
- select the closest-looking mean/std values;
- replace checkpoint statistics with current dataset statistics without proving identical action/state conventions;
- apply a generic suffix match when several datasets match;
- report MAE/MSE between model proposals and dataset actions while normalization and channel semantics are unresolved;
- execute these proposals on physical hardware.

The current `lerobot/svla_so100_pickplace` dataset metadata uses a revised SO-arm joint-frame convention (physical degrees, per the dataset revision documented in the action-semantics audit). Its action statistics differ materially from the legacy checkpoint statistics. A numerical override would therefore need an explicit coordinate-frame and training-provenance justification; a six-element shape match is insufficient.

## Decision and next route

1. Keep the successful real inference as evidence that the model forward pass runs on CPU, not as evidence of correct normalized inference or task competence.
2. Keep the existing JSONL traces, but classify their proposals as `normalization_unverified`; do not include them in prediction-error or safety-performance metrics.
3. Inspect and record both preprocessor and postprocessor tensor-stat keys in the local environment.
4. Prefer a checkpoint fine-tuned on the intended dataset/convention, with its matching pre/postprocessor artifacts saved together. The standard SmolVLA training path supplies dataset statistics to the processors; inference must then load those saved processors from the fine-tuned checkpoint.
5. Before accepting a new checkpoint, require tests proving:
   - the state normalizer transforms a known state tensor;
   - the action unnormalizer transforms a known normalized action tensor;
   - the selected statistics are unambiguous and provenance-recorded;
   - raw and processed values are different when non-identity normalization is configured;
   - the processor artifacts, dataset revision, feature names/order, robot convention and checkpoint revision are recorded in the trace.

A single-dataset fine-tuned checkpoint is the preferred next experimental candidate. This is a technical sequencing decision, not a change to the fixed dissertation topic or objectives.

## References

- LeRobot issue #4415: https://github.com/huggingface/lerobot/issues/4415
- LeRobot PR #4446: https://github.com/huggingface/lerobot/pull/4446
- SmolVLA training documentation: https://huggingface.co/docs/lerobot/smolvla
- SmolVLA checkpoint: https://huggingface.co/lerobot/smolvla_base
- Dataset: https://huggingface.co/datasets/lerobot/svla_so100_pickplace
- Local action-semantics audit: [vla-team-smolvla-action-semantics-audit-v0.1.md](vla-team-smolvla-action-semantics-audit-v0.1.md)
