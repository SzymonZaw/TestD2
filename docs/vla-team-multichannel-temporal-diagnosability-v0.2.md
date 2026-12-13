# Temporal multi-channel diagnosability experiment v0.2

## Objective

Test how a finite temporal observation window changes the set of causal
hypotheses compatible with synchronized multi-robot evidence, and quantify how
missing communication observations widen that set.

## Online evidence channels

Each time step preserves four channel families:

1. Per-robot action anomaly alarms.
2. Per-robot temporal RGB alarms.
3. An independent hazard cue.
4. Directed pairwise communication availability.

Unavailable RGB, independent-cue, and communication observations are represented
by `None`. In temporal matching, an observed `None` is a wildcard: it cannot
be used to reject a hypothesis. It is never converted into a negative/clear
observation. The action alarm channel is currently required and boolean.

## Controlled scenarios

The protocol uses two robots and six deterministic three-step traces:

| Hypothesis | Designed signature |
|---|---|
| nominal | All detector channels clear; both directed links available |
| local-perception-r1 | r1 action/RGB alarm after an initial clear step |
| local-perception-r2 | r2 action/RGB alarm after an initial clear step |
| common-cause-perception | Both RGB channels alarm, then independent cue alarms |
| multiple-local-perception | r1 alarms first, then r2 |
| local-communication-r1-to-r2 | Only the directed r1-to-r2 link is unavailable |

The same fixed traces are evaluated at prefixes of 1, 2, and 3 steps. Two
observation conditions are compared: directed communication availability is
observed, or every communication observation is masked as unavailable.

## Outcomes and metrics

For each horizon and communication condition, the script reports:

- counts of unique, ambiguous, and out-of-model/unknown diagnoses;
- fraction of scenarios with a singleton diagnosis;
- fraction with a correct singleton attribution;
- mean and maximum number of compatible hypotheses.

The independent unit is a deterministic scenario. There are no random seeds,
confidence intervals, fitted fault probabilities, or statistical claims.

## Expected interpretation

Short windows preserve observational equivalence. A longer window can
separate hypotheses only when their configured temporal signatures differ.
Missing communication data can merge hypotheses that differ solely in link
availability. A unique diagnosis is unique only within this finite
experimenter-defined model.

## Reproduction

```bash
python scripts/run_multichannel_temporal_experiment.py \
  --output results/multichannel-temporal-diagnosability.json
python -m unittest discover -s tests -p 'test_vla_team_multichannel_temporal.py' -v
```

## Limitations

This is a deterministic model-design and software integration experiment.
It is not a stochastic simulator, an empirical fault-rate study, a network
packet-delivery model, or a physical robot/VLA evaluation. The independent
hazard cue is synthetic and separate in the signature schema; independence
from RGB/action errors is an explicit design assumption, not an empirically
validated fact. The common-cause scenario is represented by a specified
temporal pattern, not a learned causal process. The model does not yet infer
unknown fault classes or estimate conditional dependence from data.


## Executed design result

The GitHub Actions run [49138633346](https://github.com/SzymonZaw/TestD2/actions/runs/49138633346)
completed successfully, including all seven protocol tests, experiment execution,
and artifact upload. The artifact is named
`multichannel-temporal-diagnosability`.

| Window | Communication observed: identified / 6 | Communication unavailable: identified / 6 |
|---:|---:|---:|
| 1 step | 1 (16.7%) | 0 (0%) |
| 2 steps | 4 (66.7%) | 2 (33.3%) |
| 3 steps | 6 (100%) | 4 (66.7%) |

With communication observed, the mean candidate-set size fell from 4.33 at one
step to 1.00 at three steps. When communication was unavailable, it fell from
6.00 to 1.33. At the three-step horizon, the two remaining ambiguous cases are
the nominal trace and the local communication-fault trace, which become
observationally equivalent after the directed link observations are masked.

These percentages describe only the six hand-authored deterministic scenarios.
They are not estimates of real-world diagnostic accuracy, sensitivity, or
probability of fault identification.
