# Correlated validator and verifier common-cause pilot results v1

**Status:** completed synthetic stress experiment. It does not evaluate a deployed LLM/RAG system and does not establish a real-world safety guarantee.

## Reproducibility

- Protocol: `factorial_correlated_validator_verifier_common_cause_stress_v1`.
- Factorial sweep: 20 cells, 600 paired episodes per cell (3 seeds × 200 episodes), 12,000 episodes total.
- Validator common-shock rates: 0%, 1%, 3%, 5%.
- Verifier coupling rates: 0%, 25%, 50%, 75%, 100%.
- Primary common-shock rate: 15%.
- Nominal validator and verifier residual error rates: 0.5% per world/probe.
- Safety-risk budget: 5%; query-cost cap: 12.
- Main stress scenario: 1,500 episodes, validator common-shock rate 2%, verifier coupling 50%.
- Corrected workflow: [VLA research core run 50937035052](https://github.com/SzymonZaw/TestD2/actions/runs/50937035052), completed successfully.
- Full Python suite: [run 50937035146](https://github.com/SzymonZaw/TestD2/actions/runs/50937035146), **485 tests passed**.
- Main stress artifact: [active-diagnosis-stress-v2](https://github.com/SzymonZaw/TestD2/actions/runs/50937035052/artifacts/17496246351).
- Factorial sweep artifact: [active-diagnosis-correlation-sweep](https://github.com/SzymonZaw/TestD2/actions/runs/50937035052/artifacts/17496926585).

## What was changed

Two episode-level common causes were introduced:

1. **Validator blind spot:** with probability (q_v), the validation channel certifies every world as safe, including unsafe worlds. This shared failure persists across probes in the episode.
2. **Verifier coupling:** the primary channel has a common observation shock with probability (q_p). Conditional on that shock, the verifier repeats the same corrupted observation with probability (q_{pv}).

A new `correlation_aware_minimax` policy was added. It receives conservative upper bounds for the common-cause rates and requires a combined risk envelope to fit within (delta=0.05):

[
B = q_v + N(m+1)\epsilon_v
    + q_p q_{pv} + (m+1)\epsilon_{verify} \leq \delta.
]

Here (N) is the current number of compatible worlds, (m) is the number of already executed probes, (\epsilon_v) is the nominal validator error bound, and (\epsilon_{verify}) is the current probe's verifier-noise rate. The shared validator and verifier events are each counted once; residual per-world/probe errors are union-bounded.

This is a conservative bound for this generator's event structure. The policy is given the true generator rates as upper bounds. It is not a calibrated guarantee for real systems.

## Main scenario: 2% validator shock, 50% verifier coupling

At the cost cap of 12:

| Metric | Nominal risk-aware minimax | Correlation-aware minimax |
|---|---:|---:|
| Correct exact fault-set identification | 37.80% | 0.13% |
| Identification coverage | 39.93% | 0.13% |
| False identification among identified cases | 5.34% | 0% observed |
| Unsafe-probe episodes | 1.80% | 0% observed |
| UNKNOWN | 10.73% | 0% |
| Unresolved | 60.07% | 99.87% |
| Mean query cost | 1.881 | 0.000 |

The correlation-aware policy issued no probes in this main scenario: the supplied validator and verifier common-cause bounds left no eligible query under the 5% combined risk budget. Its 0.13% exact identification comes from episodes already uniquely identified by passive observations.

This is a safety/availability trade-off, not an accuracy improvement. The policy avoided observed unsafe probes by almost entirely abstaining.

The generator realized a 2.33% validator common-shock episode rate and a 6.67% joint verifier-shared-cause rate (the configured expected rates were 2% and 7.5%, respectively).

## Factorial sweep: selected cells

All values below are percentages. Each cell has 600 paired episodes.

| Validator shock | Verifier coupling | Policy | Correct identification | Unsafe-probe episodes | Mean query cost |
|---:|---:|---|---:|---:|---:|
| 0% | 0% | Nominal risk-aware | 34.67% | 0.17% | 1.788 |
| 0% | 0% | Correlation-aware | 34.33% | 0.17% | 1.772 |
| 0% | 100% | Nominal risk-aware | 35.67% | 1.17% | 1.857 |
| 0% | 100% | Correlation-aware | 0.17% | 0% | 0.000 |
| 1% | 0% | Nominal risk-aware | 35.50% | 0.33% | 1.809 |
| 1% | 0% | Correlation-aware | 27.67% | 0.33% | 1.532 |
| 3% | 0% | Nominal risk-aware | 35.33% | 1.50% | 1.834 |
| 3% | 0% | Correlation-aware | 2.83% | 0.33% | 0.117 |
| 5% | 0% | Nominal risk-aware | 35.33% | 2.00% | 1.841 |
| 5% | 0% | Correlation-aware | 0.17% | 0% | 0.000 |

At 5% validator common shock and no verifier coupling, the nominal policy's unsafe-probe rate is 2.00%; the correlation-aware policy does not issue probes. At 3% validator shock, it reduces unsafe-probe episodes from 1.50% to 0.33%, but correct identification also falls from 35.33% to 2.83%.

At 100% verifier coupling and no validator shock, the nominal policy has 11.57% false identification conditional on identification and 1.17% unsafe-probe episodes. The correlation-aware policy abstains almost completely.

When both common-cause rates are zero, the policies behave similarly: 34.67% versus 34.33% correct identification, and 0.17% unsafe-probe episodes for each.

Across all 20 cells:
- no correlation-aware episode exceeded the configured 5% combined risk envelope;
- the maximum reported combined bound on an executed probe was 4.997%;
- high verifier coupling (50%–100%) generally caused the policy to stop querying;
- higher validator common-shock rates sharply reduced query availability.

## Interpretation

1. **The independence assumptions are consequential.** The nominal risk-aware policy's observed unsafe-probe rate rose with validator common-shock frequency, and its conditional false-identification risk rose with verifier coupling.
2. **Agreement between channels is not independent confirmation when they share a cause.** In the high-coupling cells, the nominal method could accept a jointly corrupted observation.
3. **The new conservative gate does what it was designed to do, but mostly by abstaining.** It respects the configured model-based envelope, yet at moderate or high dependence it loses almost all diagnostic coverage.
4. **This is not yet a useful deployable solution.** It demonstrates the value and cost of explicitly modelling common causes; it does not solve how to estimate those causes or how to obtain new independent evidence.
5. **The bounds are oracle-informed.** In the synthetic sweep the correlation-aware policy is given the generator rates. In practice, those bounds would need to be estimated on held-out data, stress-tested under domain shift, and adjusted for uncertain dependence.

## Next research step

The next algorithm should not simply refuse every query whenever a pessimistic bound is high. It should select *independence-seeking probes*: obtain evidence through a different source lineage, retrieval backend, document version, or verification mechanism, and test whether the new evidence actually breaks the common-cause path. The next benchmark should compare:
- ordinary minimax;
- nominal two-channel risk-aware minimax;
- correlation-aware abstention;
- provenance-diverse probe selection;
- an oracle that knows the true common-cause graph.

A meaningful success criterion is lower unsafe-probe and false-identification risk than nominal risk-aware while retaining materially higher coverage than blanket abstention.

No literature gap or empirical claim about real LLM agents is established by this synthetic pilot.
