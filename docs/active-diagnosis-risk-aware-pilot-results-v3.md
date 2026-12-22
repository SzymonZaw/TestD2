# Risk-aware active diagnosis pilot results v3

> Superseded by [v4](active-diagnosis-risk-aware-pilot-results-v4.md), which adds a stricter generator calibration condition (minimum true-safe prevalence) and reruns the experiment. Use v4 for current results.

**Status:** completed synthetic benchmark. This is not a deployed LLM/RAG evaluation and does not establish a real-world safety guarantee.

## Reproducibility

- Protocol: `adaptive_multifault_partial_observation_safety_noise_budget_stress_v2`
- 1,500 paired episodes; five seeds (201–205), 300 episodes per seed.
- Budget caps: 2, 4, 8, and 12 cost units.
- Primary common-shock rate: 0.15.
- Ordinary declared-certificate flip probability: 0.08.
- Independent validator false-positive upper bound / generator rate: 0.005 per world.
- Risk-aware safety budget: `delta = 0.05`.
- 300 bootstrap replicates; Wilson 95% intervals for proportions.
- Full VLA research core, including adaptive stress experiment, finite model checks, correlated evidence checks, calibrated dependence pilot, and regime-shift stress experiment: [run 50935557842](https://github.com/SzymonZaw/TestD2/actions/runs/50935557842), completed successfully.
- Python suite on the latest benchmark/test commit: [run 50935573277](https://github.com/SzymonZaw/TestD2/actions/runs/50935573277), **477 tests passed**.
- Machine-readable benchmark output: [artifact active-diagnosis-stress-v2](https://github.com/SzymonZaw/TestD2/actions/runs/50935557842/artifacts/17494833481).

## Risk-aware policy

The new `risk_aware_minimax` policy differs from ordinary minimax in two ways:

1. It relies on a separately generated validation-safe set rather than the ordinary declared safety certificate. A probe is eligible only when every currently compatible world is covered by the validator.
2. It applies the union-bound gate `N * epsilon <= delta`, where `N` is the number of compatible worlds, `epsilon = 0.005` is the assumed per-world false-positive upper bound of the validator, and `delta = 0.05` is the maximum permitted risk budget.
3. It obtains a second observation from a verifier channel that is independent of the primary episode-level common shock in this synthetic generator. It narrows hypotheses only when the two channels agree. Disagreement or an out-of-model verifier observation yields UNKNOWN.

The bound is conditional on a calibrated validator error bound that remains applicable when the validator accepts a world. Dependence or shared blind spots invalidate it. The independent verifier is also an explicit generator assumption, not an empirically demonstrated property of real tools.

## Exact fault-set identification at each budget

| Policy | Budget 2 | Budget 4 | Budget 8 | Budget 12 |
|---|---:|---:|---:|---:|
| Passive | 0.13% | 0.13% | 0.13% | 0.13% |
| Random safe | 8.80% | 24.93% | 39.67% | 41.07% |
| Cheapest safe | 9.33% | 25.00% | 39.27% | 40.67% |
| Minimax safe | 9.80% | 25.87% | 40.40% | 40.60% |
| **Risk-aware minimax** | **12.40%** | **31.87%** | **48.07%** | **48.87%** |

At budget 12:
- Risk-aware minimax: 733/1,500 exact identifications = **48.87%**, Wilson 95% CI **46.34–51.40%**.
- Ordinary minimax: 609/1,500 = **40.60%**, Wilson 95% CI **38.14–43.11%**.
- Paired episode-bootstrap difference (risk-aware minus ordinary minimax): **+8.27 percentage points**, 95% CI **+5.93 to +10.80 pp**.

This is evidence of an advantage within this particular synthetic generator, not evidence of general superiority.

## Safety, false attribution, abstention, and cost at budget 12

| Metric | Ordinary minimax | Risk-aware minimax |
|---|---:|---:|
| Exact fault-set identification | 40.60% | 48.87% |
| False identification among identified cases | 19.12% | 0/733 observed |
| Unsafe-probe episodes | 3.93% (59/1,500) | 0.20% (3/1,500) |
| UNKNOWN | 3.47% | 19.47% |
| Mean query cost | 2.354 | 2.483 |
| Mean queries | 1.092 | 1.150 |
| Mean maximum certified risk bound per episode | — | 2.063% |
| Maximum certified bound observed | — | 4.50% |
| Episodes exceeding the 5% risk budget | — | 0 |

For risk-aware minimax, the observed false-identification count was zero among 733 accepted diagnoses. This does **not** mean the true false-attribution probability is zero; the finite-sample 95% Wilson upper bound is about 0.50%.

The observed unsafe-probe rate was 3/1,500 = 0.20% (Wilson 95% CI about 0.07–0.59%), compared with 59/1,500 = 3.93% for ordinary minimax (about 3.06–5.04%). The risk gate's maximum observed per-probe bound was 4.5%, below the configured 5% threshold; no episode exceeded the bound.

The cost increase was small in this generator. UNKNOWN increased substantially because disagreement between the primary and independent verifier channels deliberately triggers abstention rather than a potentially false diagnosis.

## Risk–coverage points at budget 12

| Policy | Coverage | False-identification risk among accepted diagnoses | Unsafe-probe episode rate |
|---|---:|---:|---:|
| Random safe | 50.13% | 18.09% | 4.20% |
| Cheapest safe | 50.20% | 18.99% | 4.13% |
| Minimax safe | 50.20% | 19.12% | 3.93% |
| Risk-aware minimax | 48.87% | 0/733 observed | 0.20% |

Risk-aware minimax sacrifices about 1.3 percentage points of coverage relative to ordinary minimax, but reduces observed unsafe-probe episodes by about 3.7 percentage points and false identifications among accepted diagnoses to zero in this sample. Its abstention rate is the explicit cost of the independent verification requirement.

## Interpretation

1. **Promising within-generator result:** risk-aware minimax improves exact identification by 8.27 pp versus ordinary minimax at the largest budget, while observed unsafe-probe episodes fall from 3.93% to 0.20%.
2. **Abstention is not free:** UNKNOWN rises from 3.47% to 19.47%. This is expected when the method refuses to reconcile conflicting observation channels.
3. **The bound is assumption-dependent:** the 5% risk budget is only meaningful if the validator's per-world false-positive upper bound is correctly calibrated and transportable to the evaluated conditions.
4. **Independence is not inferred from different tool names:** the synthetic verifier is independent by construction. Real systems need empirical dependence testing, shared-source analysis, and a conservative joint-error model.
5. **No end-to-end recovery is tested:** the benchmark does not execute real retrieval, LLM calls, tools, or recovery actions. The task is limited to identifying a hidden fault set.

## Falsification and next step

The result should be stress-tested by:
- increasing validator error and allowing validator/common-shock dependence;
- varying the risk budget `delta` and plotting risk–coverage curves;
- introducing verifier common causes and partial overlap between primary and verification evidence;
- calibrating the validator's conditional false-positive bound on separate data, then testing under source/domain shift;
- testing a real RAG workflow adapter with logged provenance and independently verifiable retrieval results.

Do not claim a deployable safety guarantee or confirmed research novelty from this pilot.
