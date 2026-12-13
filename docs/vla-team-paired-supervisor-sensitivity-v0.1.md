# Paired supervisor sensitivity and rollback audit v0.1

## Purpose

This extension addresses three questions raised by the 20-seed pilot:

1. Is task-completion reduction under rollback associated with rollback being
   applied after non-hazard evidence events?
2. Does the safety/task trade-off change as primary common misses and
   independent-channel common dropouts become more frequent?
3. Do conclusions persist over a larger independent seed sample?

This remains a synthetic software experiment, not physical robot validation.

## Rollback audit

The paired experiment reports rollback units and events grouped by the
offline hazard label at the step where rollback is applied:

- rollback units/events on hazard steps;
- rollback units/events on non-hazard steps with a reported alarm;
- rollback units/events on non-hazard steps with an unavailable independent
  cue.

These are descriptive categories; they do not prove an alarm was false in a
causal or sensor-grounded sense. Ground truth is used only after the supervisor
trace has been generated.

The rollback mechanism reverses up to the configured amount of each robot's
immediately preceding abstract progress when the supervisor first transitions
from ACTIVE to STOPPED. It does not check whether that previous progress
occurred during a hazard. Consequently, a stop triggered on a non-hazard step
can reverse progress made on an earlier safe step. This is a plausible
mechanism for task-completion loss in this abstract model, not proof that
rollback caused the pilot difference in a real system. The new per-seed audit
metrics make the association inspectable.

Two unsafe-attempt denominators are reported:

- unsafe_attempt_rate: all scheduled hazard-step x robot opportunities;
- unsafe_attempt_rate_eligible: only robots not yet at goal immediately
  before the hazard step.

The eligible rate helps expose changes in task exposure caused by early goal
completion. Both are offline outcome metrics.

## Factorial sensitivity grid

scripts/run_paired_supervisor_sensitivity.py varies:

- primary-channel common-miss probability: 0, 0.1, 0.3, 0.5;
- independent-channel common-dropout probability: 0, 0.05, 0.2, 0.4.

The default grid has 16 cells. Each cell runs all five policies on matched
sensor traces for the same seed set. The default is 50 seeds per cell, 100
steps, three robots, hazard period five, and 2,000 whole-seed bootstrap
resamples. The same seed numbers are used in each cell to make scenario
comparisons easier to inspect; policy comparisons remain paired within each
cell.

Example:

    python scripts/run_paired_supervisor_sensitivity.py --seed-start 100 --seed-count 50 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 --common-miss-grid 0,0.1,0.3,0.5 --independent-dropout-grid 0,0.05,0.2,0.4 --output results/paired-supervisor-sensitivity.json

The main paired run should use at least 100 seeds:

    python scripts/run_paired_supervisor_experiment.py --seed-start 100 --seed-count 100 --steps 100 --robots 3 --hazard-period 5 --goal-progress 20 --bootstrap-samples 5000 --output results/paired-supervisor-pilot-100seeds.json

## Interpretation safeguards

- More seeds reduce Monte Carlo uncertainty within this simulator; they do not
  correct model misspecification or calibrate sensor probabilities.
- The sensitivity grid varies two common-mode parameters only. It does not
  model cross-channel shared latent causes, environmental confounding, power,
  timing or software dependencies.
- Bootstrap intervals are descriptive/exploratory. No multiplicity correction
  is applied across the grid or pairwise contrasts.
- The eligible unsafe-attempt rate is zero when no eligible hazard opportunities
  exist; interpret it alongside the reported denominator.
- A rollback/hazard association does not establish causal benefit or harm.
- No VLA inference, physical dynamics, robot connection, actuation or formal
  safety guarantee is included.
