# Synchronized multi-robot monitoring runner v0.1

## Scope

`vla_team.team_runner.TeamMonitoringRunner` is the first executable
orchestration layer joining the existing VLA adapter contract, per-robot robust
action profiles, calibrated threshold detectors, coarse alarm-pattern
classification, response selection, and the episode event contract.

It processes one synchronized observation per configured robot and records
observation, proposal, action-detector, optional RGB-perception-detector,
diagnosis, and safety-decision events. An optional single-step `HypothesisModel`
can additionally perform set-valued diagnosis over the configured robot-order
action-alarm signature; all compatible hypotheses are retained. Optional per-robot
TemporalImagePerceptionMonitor instances can score frames under
observation.images.<camera_id> using a separately fitted temporal profile
and calibrated ThresholdDetector. An
optional `SafetyGateway` can add per-robot APPROVE/REJECT/HOLD decisions using
caller-supplied timestamped `SafetyState` records and explicit numeric action
mappings. Missing safety state produces HOLD.

## Explicit limitations

- The runner is proposal-only. It has no actuator, simulator execution, or
  physical robot connection and records `execution_status=not_executed`. A gateway
  APPROVE is only permission under configured scalar limits, not execution or a
  physical-safety guarantee.
- The action anomaly score is an output-behaviour baseline, not a
  perception-failure detector. RGB perception monitoring is optional and
  independent: it reports low-level temporal feature deviation, does not fuse
  with action alarms or alter the team response, and does not establish a
  semantic perception failure or hazard.
- Perception monitoring requires exact camera frames under
  observation.images.<camera_id>. The first valid frame is warmup; missing,
  malformed, or discontinuous frames are explicitly recorded as unavailable
  with a null alarm flag, never as an all-clear. A frame gap resets that
  robot's temporal baseline and requires a new warmup frame.
- The optional set-valued diagnosis is only as sound and complete as its
  caller-supplied finite hypothesis/signature model. In this runner it consumes
  action-alarm signatures only, with a one-step horizon; it does not learn
  likelihoods, calibrate priors, or fuse RGB alarms. A singleton means unique
  within that configured model, not proven real-world causation.
- RGB temporal alarms remain a separate evidence stream and are not currently
  fused into the set-valued diagnosis; shared perception causes require an
  explicitly modeled observation process and empirical calibration.
- Alarm-pattern classes (nominal/local/common/ambiguous) are not causal
  diagnoses. The event explicitly records that causal attribution was not
  performed. Set-valued causal diagnosis remains a separate component and is
  not silently inferred from alarm counts.
- A caller must supply an explicit `action_mapper`. No joint names, channel
  order, units, or dimensional conversions are guessed. This matters for
  packed action chunks emitted by concrete adapters such as SmolVLA.
- Each robot has its own nominal profile and calibrated threshold. These must
  be fitted on the declared training/calibration partitions before test use.
- Observations are represented in the trace by metadata and keys only; raw
  image/tensor payloads are not serialized.
- Timestamps are caller-supplied monotonic experiment-clock values. Clock
  synchronization and distributed event ordering are not solved in v0.1.
- The runner accepts no ground-truth labels. Labels must be attached later by
  offline evaluation code.

## Minimal use

Construct one adapter, nominal profile, and calibrated threshold per robot.
Provide an action mapper that converts the adapter-specific proposal into a
named numeric action mapping whose channel order and dimensions match the
corresponding profile. Call `reset_episode`, then `process_step` once per
synchronized team step. Call `trace()` to retrieve the online event trace.

## Research status

This is an orchestration baseline, not the completed doctoral method. Optional
handcrafted RGB temporal feature monitoring is integrated, but learned semantic
perception, distributed communication, learned dynamic causal diagnosis, a verified
safety shield, role reassignment, rollback, closed-loop execution, and statistical
experiment orchestration remain outside this runner.


## Optional multi-channel diagnosis v0.1

The runner can accept a `MultiChannelHypothesisModel` with an explicit robot
ordering and finite allowed signatures. Each one-step signature preserves four
separate evidence families: per-robot action alarms, per-robot temporal RGB
alarms, an independent hazard cue, and directed pairwise communication
availability. RGB warm-up/missing values and unavailable independent cues are
represented as `None`; omitted communication edges are also `None`. They are
not converted to negative evidence. Communication availability is an explicit
online input supplied by the caller, not inferred from whether a message happens
to be present in a VLA observation.

The diagnosis returns all compatible hypothesis IDs and never selects between
observationally equivalent hypotheses. An identified result is unique only
within the configured finite signature model. This v0.1 implementation is
single-step, deterministic, and experimenter-specified; it does not learn
channel likelihoods, estimate common-cause rates, model temporal dependence,
or prove real-world causation. The independent cue must come from a genuinely
separate instrumented source, never from simulator ground truth.


## Finite-horizon multi-channel diagnosis v0.2

An optional `multichannel_temporal_diagnosis_model` adds a fixed-length
sliding window to the runner. The window resets at each episode boundary and
diagnosis remains in warm-up until the configured horizon is available. The
model enumerates permitted sequences of complete multi-channel signatures;
observed `None` values are treated as unavailable channels and therefore do
not constrain candidate hypotheses. All compatible hypotheses are retained.

The companion deterministic design experiment is run with:

```bash
python scripts/run_multichannel_temporal_experiment.py --output results/multichannel-temporal-diagnosability.json
```

It contains nominal, local-perception, common-cause-perception,
multiple-local-perception, and directed local communication-fault scenarios.
It compares 1-, 2-, and 3-step windows with communication observed and masked.
This tests finite-model distinguishability and missing-data effects, not
stochastic fault probabilities or physical robot behaviour. The scenario
signatures are constructed by the experimenter and should be treated as
protocol fixtures, not empirical fault distributions.
