# Offline SmolVLA inference traces v0.1

## Purpose

After the first successful real inference, preserve an auditable record connecting the selected LeRobot dataset frame, the checkpoint/configuration and runtime, and the VLA action proposal. This supports later offline analysis and replay preparation; it is not a multi-robot experiment by itself.

## Output

The smoke command accepts `--trace-output results/smolvla-traces.jsonl`. Each invocation appends one JSONL record containing:

- dataset ID, episode, step, absolute frame index and task instruction;
- proprioceptive state and the dataset's reference action, explicitly distinguished from the VLA proposal;
- image input shape, dtype, byte count and SHA-256 fingerprint (raw image tensors are not copied);
- checkpoint identifier, adapter/model identifier, config class, input feature map and a canonical config fingerprint;
- camera rename map and `empty_cameras`;
- Python, PyTorch and LeRobot versions, selected device and inference duration;
- proposal action values, shape and termination metadata;
- an explicit `executed: false` record.

The trace is strict JSON (non-finite values are rejected). Repeated runs append records rather than overwrite prior observations.

## Reproducibility limits

The checkpoint name and configuration fingerprint do not pin or hash the model weight files. The dataset ID is recorded, but a mutable Hub revision is not automatically resolved/pinned by this first implementation. For a publication-grade dataset, archive the Hub dataset and checkpoint commit revisions and retain the actual image data or a durable content-addressed copy. Image hashes only verify byte identity when the same decoded tensor representation is reconstructed; decoder/library changes may affect decoded bytes.

The dataset's `action` is a reference label for the selected frame, not an execution log. The VLA proposal is a model output and is never sent to hardware. One frame and one inference do not establish task success, model competence, failure detection, correlation, diagnosis, or safe reconfiguration.

## Run

```powershell
python -m vla_team.smolvla_smoke --dataset-id lerobot/svla_so100_pickplace --episode 0 --step 0 --checkpoint lerobot/smolvla_base --empty-cameras 1 --trace-output results/smolvla-traces.jsonl
```

For the two-camera dataset, pass the top/wrist rename map as in the v0.4 smoke instructions. This remains an offline single-model data-capture step toward Z2-Z4; it does not replace the fixed doctoral charter or implement a multi-robot team.
