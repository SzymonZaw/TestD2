# Temporal diagnosis with an independent evidence channel v0.1

## Purpose

This module adds a conservative diagnosis baseline for a synchronized team
observation window. It combines per-robot primary hazard flags with a separate
task-level hazard cue and retains the temporal order of consecutive steps.

The independent cue is an input from a separately instrumented source. The
module does not synthesize it from simulator ground truth, does not inspect
fault labels, and does not infer a cue from the primary robot flags.

## API

- `EvidenceStep`: step index, stable robot ordering, primary binary flags, and
  independent cue (`True`, `False`, or `None` when unavailable).
- `diagnose_temporal_evidence(...)`: validates a contiguous window and returns
  a set-valued diagnosis, evidence counts, and a persistence indicator.

Example:

```python
from vla_team.evidence_diagnosis import EvidenceStep, diagnose_temporal_evidence

window = (
    EvidenceStep(10, ("r1", "r2", "r3"), (False, False, False), True),
    EvidenceStep(11, ("r1", "r2", "r3"), (False, False, False), True),
)
result = diagnose_temporal_evidence(window)
print(result.status, result.candidate_hypothesis_ids)
```

## Interpretation

A positive independent cue while every primary channel reports clear is
consistent with a team-wide primary miss. It is not uniquely diagnostic:
multiple simultaneous local misses and a false-positive independent cue remain
alternative explanations. Persistent corroboration is reported as an evidence
count/boolean, not converted into a probability or causal certainty.

A negative cue does not establish that the scene is safe. The nominal-clear
and joint-miss explanations remain compatible. Missing cue values are treated
as unavailable, never as negative evidence. Mixed primary flags retain both
local-miss and false-alarm explanations.

The current implementation intentionally does not identify a causal
hypothesis as a singleton. This is a conservative evidence-accounting
baseline, not a probabilistic temporal model, a validated sensor-fusion method,
or a safety monitor.

## Data integrity requirements

- The independent cue must come from a separately specified/instrumented
  source in the experiment.
- Do not populate the cue from `GroundTruthStep.actual_hazard`,
  `hazard_steps`, fault labels, or any offline evaluation artifact.
- Record the cue's sensor identity, calibration, timestamp, missingness and
  failure model in the episode manifest before using it in a scientific claim.
- Keep online evidence and offline labels in separate artifacts.
- Robot ordering must be stable and step indices contiguous within each window.

## Limitations and next work

This v0.1 module consumes evidence records but is not yet wired into
`DeterministicTeamSimulator`, `TeamMonitoringRunner`, or SmolVLA. It assumes
the caller has already synchronized the independent cue with the robot step.
It does not model cue sensitivity/specificity, shared cue failure, latency,
calibration drift, or conditional dependence. The next integration step must
add an explicit noisy independent-sensor model with separately injected local
and common cue faults, then estimate/calibrate its reliability on disjoint
episodes. Only then should a probabilistic dynamic diagnosis model be fitted.

Run tests:

```bash
python -m unittest discover -s tests -p "test_vla_team_evidence_diagnosis.py" -v
```
