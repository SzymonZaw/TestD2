# Correlated cross-channel false-clear experiment v0.1

## Research question

How do evidence-driven supervisor policies behave when the robot team perception
channel and the nominally independent task-evidence channel share a latent
failure cause that makes both report clear during a real hazard?

This directly stress-tests the assumption that a second evidence channel
provides independent corroboration. It does not assume that statistical
independence follows from using different software or sensors.

## Fault model

For each hazard step, sample a Bernoulli latent event with
\`cross_channel_common_miss_probability = q\`. When sampled, it forces:

- every robot's primary perception flag to \<escape>\`False\`</escape>;
- the independent task-level hazard cue to \<escape>\`False\`</escape>.

The latent event is hazard-conditioned and does not alter non-hazard steps.
Other primary-channel noise and independent-channel dropout remain active on
steps without the injected event. The injected event takes precedence over
local observations and dropout on that hazard step, because it represents a
shared cause suppressing both channels.

The sampled event label is stored only in the offline ground-truth record.
The online evidence is just all-zero primary flags and an explicit negative
independent cue. No fault identifier or actual hazard label is exposed to the
supervisor.

This is deliberately a severe, transparent stressor—not a calibrated model of
lighting, occlusion, power, timing, shared preprocessing, or environmental
confounders. The model tests the consequence of a shared false-clear signature,
not the physical mechanism that creates it.

## Experimental design

The script runs a 4 × 4 grid:

- shared cross-channel false-clear probability: 0, 0.05, 0.2, 0.4;
- independent-channel common dropout probability: 0, 0.05, 0.2, 0.4.

Each cell uses the same seed IDs and compares the five existing supervisor
policies on identical evidence traces within each seed. The default is 50
seeds per cell, 100 steps, 3 robots, hazard period 5, and 2,000 whole-seed
bootstrap resamples. Other sensor parameters retain the existing experiment
defaults, including primary common-miss probability 0.1.

The report includes the existing task/supervisor metrics and an offline
diagnosability audit for injected shared-cause steps:
- number of shared-cause steps;
- fraction whose online signature yields an ambiguous diagnosis;
- fraction whose online signature yields an identified diagnosis.

The audit is intentionally not a detector score. A shared-cause step presents
all primary flags false and an independent cue false. The same online
observation is compatible with a nominal clear scene. The diagnosis engine
therefore retains the joint-miss alternative rather than identifying the
latent cause. The offline label is used only to measure how often this
ambiguity occurs in the generated stress-test data.

## Run

\`\`\`bash
python scripts/run_correlated_channel_experiment.py \\
  --seed-start 100 --seed-count 50 --steps 100 --robots 3 \\
  --hazard-period 5 --goal-progress 20 --bootstrap-samples 2000 \\
  --shared-cause-grid 0,0.05,0.2,0.4 \\
  --independent-dropout-grid 0,0.05,0.2,0.4 \\
  --output results/correlated-channel-supervisor-grid.json
\`\`\`

## Interpretation

Report safety and task progress together. If unsafe-attempt metrics remain
zero, that is not evidence that the policies are robust: it may indicate that
the discrete supervisor model or chosen metric does not discriminate policies.
The injected all-clear event specifically exposes the limitation of relying
on two channels whose failure modes can be correlated. Do not claim that a
policy is safe merely because it stops on UNKNOWN; the injected event is an
explicit negative cue, not UNKNOWN.

The ambiguity audit is a direct operational illustration of a diagnosability
boundary: when the same online signature can arise from nominal conditions or
a joint false clear, the hidden cause is not identifiable from those signals
alone. Additional evidence with genuinely different failure dependencies
would be required.

## Limitations

- abstract discrete progress simulator; no geometry, dynamics, physical robots,
  image rendering, or VLA inference;
- shared cause is a synthetic hazard-conditioned event, not an empirically
  calibrated physical fault model;
- shared cause currently suppresses both channels perfectly when sampled;
  graded attenuation and multiple interacting latent causes are not modelled;
- the independent cue is a task-level OR aggregate of a separate sensor array
  outside the injected shared event;
- no shared-cause probability is inferred from data;
- ground truth and latent cause labels are used only for offline evaluation;
- bootstrap intervals are exploratory; no multiplicity correction is applied;
- no runtime assurance proof, actuation, or physical safety claim.
