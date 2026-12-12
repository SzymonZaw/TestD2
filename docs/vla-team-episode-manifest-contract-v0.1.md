# Episode and experiment manifest contract v0.1

This contract is the shared record format for later detector, diagnosis,
safety-supervisor, reconfiguration, and simulator integrations.

## Python API

- `EpisodeEvent` records one event with episode/robot/step identity and a
  non-negative timestamp.
- `EpisodeTrace` validates event identity, unique event IDs, and monotonic
  event timestamps.
- `EpisodeTrace.online_events()` excludes ground-truth labels.
- `EpisodeTrace.ground_truth_events()` exposes labels only to offline
  evaluation code.
- `ExperimentManifest` records the run ID, source commit, configuration,
  seed, protocol, and optional model/dataset/environment provenance.

Example:

```python
from vla_team.episode import (
    EpisodeEvent, EpisodeEventKind, EpisodeTrace, ExperimentManifest,
)

observation = EpisodeEvent(
    event_id="ep-01-r1-step-0-observation",
    episode_id="ep-01",
    robot_id="robot-1",
    step_index=0,
    timestamp=0.0,
    kind=EpisodeEventKind.OBSERVATION,
    payload={"observation_ref": "frames/ep-01/r1/0"},
)
trace = EpisodeTrace("ep-01", (observation,))

manifest = ExperimentManifest(
    run_id="pilot-001",
    git_commit="<full-source-commit-sha>",
    config={"scenario": "common_cause_occlusion"},
    seed=42,
    protocol="multi_robot_vla_pilot_v1",
)
manifest.write_json("results/pilot-001/manifest.json")
```

## Data separation requirements

1. Detector, diagnosis, and online policy inputs must be assembled only from
   `online_events()`.
2. Ground-truth labels must be recorded as
   `kind=GROUND_TRUTH` and `ground_truth_only=True`.
3. Ground truth is reserved for offline scoring; it must not be passed into
   model prompts, detector features, diagnosis likelihoods, or safety policy
   inputs.
4. Event payloads are strict JSON metadata. Store large images/tensors as
   external artifacts and reference them; do not embed binary arrays.
5. The trace validates ordering and identity, but does not claim synchronized
   physical clocks or causal correctness. Those require explicit simulator or
   hardware timing models.

## Schema

The JSON representation is described by
`schemas/vla-team-episode-0.1.schema.json`. Python validation is authoritative
for cross-event constraints such as unique IDs and monotonic timestamps;
JSON Schema validates the per-record structure.

## Limitations

This is a data/provenance contract, not a simulator, detector, diagnosis
algorithm, runtime safety mechanism, or physical robot interface. Version 0.1
does not yet define clock synchronization, artifact hashing, distributed event
ordering, or a full dataset split registry.
