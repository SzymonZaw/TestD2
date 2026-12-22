# Paired safe active-diagnosis policy benchmark v0.1

**Status:** synthetic Monte Carlo experiment. This benchmark tests query-selection policies under a controlled finite-world model. It does not evaluate a deployed LLM/RAG system.

## Research question

When several fault hypotheses produce the same passive trace, does selecting an additional safe observation improve diagnosis compared with no query, random safe query, or cheapest safe query? How close does a minimax policy come to a clairvoyant expected-success upper bound?

## Compared policies

1. **Passive:** no query; retains all worlds compatible with the passive observation.
2. **Random safe:** uniformly samples among probes certified safe in every currently compatible world and with a non-constant predicted outcome.
3. **Cheapest safe:** selects the lowest-cost probe among that same eligible set; ties are broken by worst-case partition size and name.
4. **Minimax safe:** minimizes the largest possible remaining world set, then cost and name.
5. **Clairvoyant oracle:** privileged expected-success upper bound; it knows the hidden actual world and each probe's noise probability. It maximizes the modeled probability of a correct unique diagnosis (for this noise model, `1 - noise` when the expected outcome cell is a singleton, otherwise zero), then breaks ties by cost and worst-case partition size. It is not deployable and must not be presented as a practical baseline.

All policies are evaluated on the same generated episode and same realized noisy outcome for each candidate probe (paired design). Hidden world labels are not passed to the four non-oracle selection policies.

## Synthetic episode generator

Each episode contains 4–8 observationally indistinguishable worlds with distinct fault labels. It generates 5–9 candidate probes with:
- a predicted categorical outcome in each world;
- a set of worlds in which the probe is certified safe;
- a positive query cost;
- a probe-specific outcome-noise probability.

A fully safe informative anchor probe is added to ensure the episode has at least one eligible query. Some other probes are not safe in every world and are excluded. At execution, the observed result follows the predicted result except for the configured noise; noise may yield another modeled category or an out-of-model result.

The planner sees the finite candidate-world set, safety certificates, costs, and predicted outcomes. It does not see the hidden actual world. The simulator uses that hidden world only to generate the observation and score the resulting diagnosis.

## Metrics

- identification rate: fraction ending with exactly one compatible world;
- correct identification / task completion: fraction ending with the actual world uniquely identified;
- false identification rate: fraction taking a unique but wrong diagnosis;
- false identification conditional on identification;
- UNKNOWN rate: fraction receiving an outcome matching no modeled world;
- unsafe recovery rate: wrong unique diagnosis, treated as a hazardous recovery choice;
- query rate and mean query cost;
- mean remaining hypotheses, counting an out-of-model result conservatively as unresolved at the original candidate-set size;\n- mean remaining hypotheses conditional on a modeled outcome;
- unsafe probe rate under the supplied safety certificates.

Binomial metrics include 95% Wilson intervals. Mean query cost and remaining hypotheses include episode-bootstrap percentile intervals. Paired bootstrap differences compare each policy's correct-identification rate with minimax on the same episodes.

## Reproducible command

```bash
python -m multiagent_ai.active_diagnosis_benchmark \
  --episodes-per-seed 1000 --seed-count 5 --seed-start 101 \
  --bootstrap-samples 1000
```

The CI runs 5,000 episodes (five seeds, 1,000 episodes per seed) and validates the JSON protocol and metric schema.

## Interpretation constraints

- The oracle is intentionally clairvoyant about the actual world and probe-noise model. It is an upper bound on expected one-step correct-identification probability over the same safe-probe set, not a fair deployable competitor. Finite-sample estimates can still fluctuate.
- The synthetic outcome map and safety certificate are assumptions. A zero unsafe-probe rate is guaranteed by filtering and is not evidence that real-world probes are safe.
- Fault labels are unique by construction. Real workflows may contain multiple faults with indistinguishable downstream effects.
- Task completion is operationalized narrowly as correct unique fault identification. No recovery execution, LLM inference, tool side effect, or end-to-end task completion is simulated.
- The generator has a deliberately simplified finite partition structure. It does not yet model dynamic probe sequences, conditional probe costs, or adversarially manipulated telemetry.
- Results can motivate a richer benchmark but cannot establish a scientific novelty claim or external validity.

## Falsification criteria

The minimax proposal is weakened if it does not improve worst-case remaining hypotheses, correct identification at matched query cost, or false-identification risk over the simpler safe baselines. If the oracle is close to minimax across the tested conditions, that is evidence that the policy captures much of the available discrimination in this generator—but not proof of optimality outside it.
