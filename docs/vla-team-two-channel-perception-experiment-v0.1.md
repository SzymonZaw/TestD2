# Noisy two-channel perception experiment v0.1

## Scope

This experiment adds a stochastic perception layer to the deterministic team
task simulator. It samples two distinct evidence channels from the simulator's
world state:

1. **Primary robot perception:** one binary hazard flag per robot, with
   nominal sensitivity/specificity, a shared common-miss event, and residual
   robot-local misses and false alarms.
2. **Independent task evidence:** a separate per-robot sensor array aggregated
   into one task-level cue. It has its own sensitivity/specificity, local
   sensor dropout, and common channel dropout. The aggregate cue is
   `True`, `False`, or `None` when the entire channel is unavailable.

The independent cue is not copied from the primary flags. Its sensors have
separate random draws and explicit local/common failure mechanisms.

## Run

```bash
python scripts/run_two_channel_experiment.py \
  --episodes-steps 1000 --robots 3 --hazard-period 5 --seed 2026 \
  --primary-sensitivity 0.95 --primary-specificity 0.98 \
  --primary-common-miss 0.10 --independent-sensitivity 0.90 \
  --independent-specificity 0.97 --independent-dropout 0.05 \
  --independent-local-dropout 0.03 --temporal-window 3 \
  --output results/two-channel-pilot.json
```

The output contains separate `online_evidence` and
`offline_ground_truth` objects. Online evidence has only the per-robot
primary flags and independent cue. Offline labels record the actual hazard
and sampled latent fault events. The evaluator is passed the combined
experiment object, but the diagnosis function receives only the online
`EvidenceStep` records.

## Compared methods

All binary baselines use the exact same time steps and hazard labels:

- primary OR;
- primary majority;
- primary disagreement;
- independent task cue.

For each binary method, report TP/TN/FP/FN, TPR, FPR, accuracy and miss rate.
Temporal diagnosis is set-valued and evaluated separately by identified,
ambiguous, unknown and persistent-corroboration fractions. Those values are
not binary accuracy and must not be ranked directly against it.

## Reproducibility and interpretation

The simulator and sensor layer use a fixed seed. Probability parameters are
illustrative experimental controls, not empirically calibrated sensor
reliabilities. Report results across multiple seeds and perform sensitivity
analysis before drawing conclusions. A single seed is a software smoke test.

The independent channel represents a separate array of task-level evidence
sensors; the OR aggregation is an explicit design choice. It does not imply
physical independence in a real robot deployment. Common environmental
conditions, shared power, mounting, timing, and software may still correlate
the channels. Those dependencies require explicit factors and empirical
measurement in later versions.

## Limitations

- abstract discrete task; no spatial geometry, physics or camera rendering;
- no VLA inference or action execution;
- primary perception observations are sampled for diagnosis and do not yet
  drive the simulator's task actions;
- no empirically calibrated sensor parameters;
- no dynamic Bayesian network or probabilistic causal diagnosis;
- no safety supervisor, role reassignment or rollback;
- no physical robot connection and no safety claim.

This is an experimental data-generation and matched-evaluation baseline, not
evidence of a validated scientific contribution.
