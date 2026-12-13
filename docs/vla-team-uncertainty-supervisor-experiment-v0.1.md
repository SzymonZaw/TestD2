# Uncertainty-aware supervisor experiment v0.1

## Purpose

This extension isolates the control consequences of an unavailable independent
perception channel. The semantic contract is strict: `independent_hazard_cue=None`
means **UNKNOWN**, never a negative observation and never evidence that the scene
is clear. UNKNOWN always commands HOLD and cannot advance the all-clear recovery
streak.

## Policies

The paired experiment compares five policies on the exact same sampled evidence
trace within each seed:

1. `or_stop`: existing one-clear-step stop baseline, no rollback.
2. `legacy_fail_closed_rollback`: previous behavior, including rollback when
   the independent channel is unavailable.
3. `unknown_hold`: holds on UNKNOWN, does not rollback solely because of
   unavailability, and requires two consecutive explicit all-clear steps.
4. `bounded_wait_recovery`: same fail-closed UNKNOWN handling, no rollback on
   unavailability, but requires three consecutive explicit all-clear steps
   before resuming. This is a bounded recovery-confirmation policy, not a
   timed hardware retry or permission to continue in degraded mode.
5. `hazard_evidence_rollback`: stops on UNKNOWN but rolls back only when a
   positive primary flag or positive independent cue is present.

A positive alarm still triggers rollback in the last policy. A missing cue does
not. Existing legacy behavior remains available for direct comparison.

## Run

Single dropout setting / 50 matched seeds:

```bash
python scripts/run_uncertainty_supervisor_experiment.py --seed-start 100 --seed-count 50 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 --independent-dropout-grid 0,0.05,0.2,0.4 --output results/uncertainty-supervisor-dropout-grid.json
```

The script executes a dropout grid; each cell reuses the same seed IDs and
policy pairing. Bootstrap resampling is over whole seeds. The JSON includes
policy summaries, paired differences, UNKNOWN frequency/hold metrics, and
task/safety outcomes.

## Interpretation

Report safety and task progress together. A policy that holds indefinitely can
have zero unsafe advances while failing to complete the task. The
`hazard_evidence_rollback` comparison tests whether rollback caused by
unavailability alone accounts for lost progress in the synthetic model.
The three-clear-step policy tests the cost of stricter recovery confirmation.

## Limitations

- abstract discrete progress simulator, not physical robot dynamics;
- synthetic sensor parameters are not empirically calibrated;
- no shared latent common cause between the two channels is modelled;
- bounded wait is a recovery confirmation rule, not a wall-clock timeout or
  sensor-repair protocol;
- ground truth is used only for offline scoring;
- confidence intervals are exploratory, with no multiplicity correction;
- no VLA inference, actuation, runtime assurance proof, or physical safety claim.
