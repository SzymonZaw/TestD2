# Paired multi-seed supervisor ablation v0.1

## Research question

Does the evidence-driven supervisor improve the safety/task-completion trade-off
relative to simple alternatives, and which of its two added mechanisms
(rollback and monitor-role reassignment) contributes measurable value?

This is a pilot experiment protocol and implementation, not a result claim.

## Five matched policies

Each policy is evaluated on the exact same sampled evidence trace within a
seed, with the same robot count, hazard schedule, sensor-noise parameters and
task horizon.

1. **open_loop** — robots advance whenever they have not reached the goal;
   perception evidence is ignored.
2. **or_stop** — stop on any primary alarm, positive independent cue, or
   unavailable independent cue; resume on the next all-clear step.
3. **full_supervisor** — fail-closed stop, two consecutive all-clear steps to
   resume, bounded one-unit rollback, and monitor-role reassignment.
4. **no_rollback** — full supervisor with rollback disabled.
5. **no_reassignment** — full supervisor with monitor-role reassignment
   disabled.

The OR-stop baseline uses one clear step to resume and no rollback or
reassignment. The two ablations differ from the full supervisor in one
mechanism each.

## Paired design and uncertainty

The independent sampling unit is the seed. For each seed, the task hazard
schedule is fixed and both perception channels are sampled once. All five
policies consume the same immutable `SensorEvidenceTrace`. The output stores
the per-seed result for every policy and an explicit record of each matched
input.

The report includes:
- unsafe-attempt rate: advances on ground-truth hazard steps divided by
  hazard-step × robot opportunities;
- stopped fraction;
- task-completion fraction: mean per-robot progress divided by goal capacity;
- task success, rollback units and total progress;
- bootstrap 95% percentile intervals for each policy mean;
- paired bootstrap intervals for every pairwise policy difference.

Bootstrap resampling is over whole seeds, preserving within-seed pairing and
temporal dependence. The pilot uses 20 seeds by default and 2,000 bootstrap
resamples. Increase the seed count for confirmatory work. Pairwise intervals
are exploratory and currently have no multiplicity correction; do not treat
borderline intervals as confirmatory hypothesis tests.

## Reproduction

From the repository root:

```bash
python scripts/run_paired_supervisor_experiment.py \
  --seed-start 100 \
  --seed-count 20 \
  --steps 100 \
  --robots 3 \
  --hazard-period 5 \
  --goal-progress 20 \
  --bootstrap-samples 2000 \
  --output results/paired-supervisor-pilot.json
```

For a quick smoke run:

```bash
python scripts/run_paired_supervisor_experiment.py \
  --seed-start 1 --seed-count 4 --steps 20 --robots 3 \
  --hazard-period 4 --goal-progress 8 --bootstrap-samples 200 \
  --output results/paired-supervisor-smoke.json
```

All random streams are seeded from the seed value. The bootstrap itself uses
fixed deterministic seeds. JSON output contains design metadata, per-seed
metrics, policy summaries and pairwise contrasts.

## Interpretation

No single metric is sufficient. A policy that stops constantly can reduce
unsafe attempts while preventing task completion. Compare unsafe-attempt rate
with stopped fraction and task-completion fraction together. Also inspect the
paired differences between full supervisor and OR-stop, no-rollback, and
no-reassignment: these isolate whether the additional mechanisms offer value
beyond simple stopping.

An interval crossing zero does not establish equivalence; it may reflect
insufficient independent seeds. Report the raw per-seed outcomes and increase
the number of seeds before drawing strong conclusions.

## Limitations

- discrete progress task, not physical dynamics or a collision simulator;
- sensor error probabilities are illustrative, not calibrated against data;
- shared environmental, power, timing and software causes across the two
  channels are not represented in this experiment;
- deterministic monitor rotation is not optimized role allocation;
- rollback is progress arithmetic, not trajectory or actuator reversal;
- the bootstrap intervals describe variability across this synthetic seed
  generator, not uncertainty over real deployments;
- no VLA inference, robot connection, actuation, formal guarantee or safety
  certification.

This experiment is useful for testing the software protocol and detecting
obvious policy trade-offs. It cannot establish physical robot safety or
validate the dissertation's scientific hypotheses on its own.


## Follow-up analysis

The extended follow-up adds an exposure-adjusted unsafe-attempt denominator
and an offline audit of rollback units by hazard/evidence category. It also
provides a 4 × 4 sensitivity grid over primary common-miss probability and
independent-channel common-dropout probability, plus a 100-seed main-run
configuration. See [Paired supervisor sensitivity and rollback audit v0.1](vla-team-paired-supervisor-sensitivity-v0.1.md)
for the updated protocol, commands and interpretation safeguards.
