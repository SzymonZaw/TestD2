# Provenance-diverse active diagnosis: pilot results v1

**Status:** completed synthetic experiment. This is a negative/qualifying result: the provenance-diverse policy did not outperform the correlation-aware baseline in this generator.

## Reproducibility

- Protocol: `provenance_diverse_active_diagnosis_sweep_v1`.
- Eight factorial cells: global common-cause rate 0%, 1%, 3%, 5% × within-root shock rate 5%, 15%.
- 5 seeds × 100 episodes per cell = 500 episodes per cell; 4,000 total.
- Eight source-root groups and fourteen candidate probes per episode.
- Each probe exposes three candidate evidence channels; provenance-diverse and correlation-aware policies use two channels per query. The oracle can inspect all three.
- Each acquired channel costs 0.5 units; all policies share a total cost cap of 12.
- Validator common-shock rate 1%; per-world validation flip bound 0.1%; per-channel observation noise bound 0.2%.
- Risk budget: 5%.
- Full workflow: [VLA research core run 50939968847](https://github.com/SzymonZaw/TestD2/actions/runs/50939968847).
- Full Python test suite: [run 50939968785](https://github.com/SzymonZaw/TestD2/actions/runs/50939968785), **493 tests passed**.
- Benchmark artifact: [provenance-diverse-active-diagnosis](https://github.com/SzymonZaw/TestD2/actions/runs/50939968847/artifacts/17498515354).

## Compared policies

- **Minimax:** one channel, declared safety certificate, worst-case partition minimization.
- **Nominal two-channel:** two channels, validation certificate, agreement required, no explicit common-cause model.
- **Correlation-aware:** two channels, cumulative risk gate for global and within-query shared-source errors; it may reuse source roots across successive probes.
- **Provenance-diverse:** two channels from distinct source roots; neither root may be reused in later probes; disagreement preserves the current hypothesis set and triggers a fresh probe from unused roots.
- **Oracle:** privileged comparator with knowledge of the actual world and realized latent shocks.

The two conservative methods use a cumulative union bound:
[
B_2 = q_v + N(m+1)\epsilon_v + q_0 + (m+1)q_g^{(2)} \leq \delta.
]
The local two-channel error bound (q_g^{(2)}) is (q_g+2\epsilon_c) for a same-root pair and ((q_g+\epsilon_c)^2) for a distinct-root pair. The global episode shock is counted once. The validator and local observation terms are union-bounded across the adaptive query sequence.

## Aggregate results

The following are unweighted means across the eight equally sized factorial cells (500 episodes per cell).

| Policy | Correct exact identification | Coverage | False identification among identified | Unsafe-probe episodes | Mean acquisition cost |
|---|---:|---:|---:|---:|---:|
| Minimax | 61.42% | 70.52% | 13.12% | 4.55% | 0.705 |
| Nominal two-channel | 64.60% | 68.40% | 5.72% | 1.50% | 1.593 |
| Correlation-aware | 24.47% | 24.80% | 1.17% | 0.27% | 0.656 |
| Provenance-diverse | 21.18% | 21.45% | 1.15% | 0.30% | 0.613 |
| Oracle | 62.20% | 62.20% | 0% | 0% | 1.823 |

The oracle is privileged and is not a deployable baseline. The conservative policies have much lower coverage than nominal two-channel because their cumulative risk gate frequently abstains.

**Main finding:** provenance diversity did not improve on correlation-aware minimax. Across the eight cells it had 3.29 percentage points lower mean correct-identification rate, 3.35 points lower coverage, almost identical conditional false-identification risk (1.15% vs 1.17%), and slightly higher unsafe-probe rate (0.30% vs 0.27%). Its mean cost was also slightly lower because it abstained more often.

## Selected cell comparisons

All rates are percentages.

| Global shock | Within-root shock | Policy | Correct identification | Coverage | False ID given identification | Unsafe probes |
|---:|---:|---|---:|---:|---:|---:|
| 0% | 5% | Correlation-aware | 68.0 | 68.4 | 0.6 | 0.6 |
| 0% | 5% | Provenance-diverse | 57.2 | 57.4 | 0.3 | 0.6 |
| 0% | 15% | Correlation-aware | 12.2 | 12.4 | 1.6 | 0.8 |
| 0% | 15% | Provenance-diverse | 12.2 | 12.4 | 1.6 | 0.8 |
| 1% | 5% | Correlation-aware | 63.6 | 64.4 | 1.2 | 0.2 |
| 1% | 5% | Provenance-diverse | 52.0 | 52.6 | 1.1 | 0.2 |
| 1% | 15% | Correlation-aware | 9.4 | 9.8 | 4.1 | 0.0 |
| 1% | 15% | Provenance-diverse | 9.4 | 9.8 | 4.1 | 0.0 |
| 3% | 5% | Correlation-aware | 42.6 | 43.4 | 1.8 | 0.6 |
| 3% | 5% | Provenance-diverse | 38.6 | 39.4 | 2.0 | 0.8 |
| 3% | 15% | Correlation-aware | 0.0 | 0.0 | — | 0.0 |
| 3% | 15% | Provenance-diverse | 0.0 | 0.0 | — | 0.0 |
| 5% | 5% | Correlation-aware | 0.0 | 0.0 | — | 0.0 |
| 5% | 5% | Provenance-diverse | 0.0 | 0.0 | — | 0.0 |
| 5% | 15% | Correlation-aware | 0.0 | 0.0 | — | 0.0 |
| 5% | 15% | Provenance-diverse | 0.0 | 0.0 | — | 0.0 |

The provenance-diverse policy did reduce the number of repeated source roots by construction, but this did not translate into better diagnosis in this generator. Where the common-cause bound was high, it abstained just as the correlation-aware policy did. In lower-risk cells, it was more selective and had lower coverage without a consistent reduction in unsafe probes.

## Risk-envelope checks

- No correlation-aware or provenance-diverse episode exceeded the configured 5% cumulative model-based risk envelope.
- The largest observed reported bound was 4.97%.
- Zero observed exceedances do not prove the true risk is zero; the bound is conditional on the generator's event model and the supplied upper bounds.
- The generator makes source-root shocks independent conditional on a global episode shock. Real systems may have additional hidden shared causes, so distinct provenance roots are not automatically statistically independent.

## Interpretation

This experiment **does not support the claim that simply requiring distinct source roots improves active diagnosis**. In the current setup, provenance-diverse selection is mostly a stricter query-eligibility rule. It pays with coverage and does not materially improve conditional false-attribution risk over the correlation-aware baseline.

The next useful step is therefore not another synthetic variant of the same policy. It is to instrument a real multi-agent RAG workflow and measure whether provenance roots correspond to meaningful independent evidence. The policy should then be compared against a stronger baseline that explicitly models cross-query root reuse and shared upstream dependencies, with cost-matched evaluation.

## Limits

- All episodes, faults, probes, provenance roots, observations, and safety certificates are synthetic.
- The risk-aware policies receive generator parameters as upper bounds; the benchmark does not learn them from data.
- The oracle knows the actual world and realized latent shocks.
- No live LLM, retriever, external tool, or downstream recovery action is executed.
- These results do not establish a real-world guarantee or a confirmed research gap.
