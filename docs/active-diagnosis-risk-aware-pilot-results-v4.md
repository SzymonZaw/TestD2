# Risk-aware active diagnosis pilot results v4

**Status:** completed synthetic benchmark with an explicit validator-prevalence assumption. Not a deployed LLM/RAG evaluation and not a real-world safety guarantee.

## Reproducibility

- Protocol: `adaptive_multifault_partial_observation_safety_noise_budget_stress_v2`
- 1,500 paired episodes; five seeds (201–205), 300 episodes per seed.
- Budget caps: 2, 4, 8, and 12 cost units.
- Primary common-shock rate: 0.15.
- Ordinary declared-certificate flip probability: 0.08.
- Independent validator membership-flip probability / assumed per-world false-positive upper bound: 0.005.
- Risk budget: `delta = 0.05`.
- 300 bootstrap replicates; Wilson 95% intervals for proportions.
- Stress benchmark and artifact: [VLA research core run 50935867916](https://github.com/SzymonZaw/TestD2/actions/runs/50935867916), artifact [active-diagnosis-stress-v2](https://github.com/SzymonZaw/TestD2/actions/runs/50935867916/artifacts/17493749898). The adaptive stress step, upload, and subsequent finite-model and correlated-evidence tests passed; the full workflow was still running later steps when the artifact was captured.
- Python suite for prior implementation revision: [run 50935573277](https://github.com/SzymonZaw/TestD2/actions/runs/50935573277), 477 tests passed. A newer run covering the prevalence-floor test was queued/in progress at report time.

## Risk-aware policy

The `risk_aware_minimax` policy:
1. Uses a separately generated validation-safe set rather than the ordinary declared safety certificate.
2. Requires every currently compatible world to be covered by that validation certificate.
3. Applies the union-bound gate `N * epsilon <= delta`, where `N` is the number of compatible worlds, `epsilon = 0.005` is the assumed per-world false-positive upper bound, and `delta = 0.05`.
4. Obtains a second observation from a verifier channel independent of the primary episode-level common shock in this synthetic generator. It narrows hypotheses only when the two channels agree; disagreement or an out-of-model verifier result yields UNKNOWN.

To make the stated calibration bound coherent in this generator, each probe's true-safe set is sampled with prevalence of at least 62%; the validator symmetrically flips safe/unsafe membership with probability 0.005. Under that prevalence floor, the posterior probability that a world is unsafe given a positive validation certificate is bounded above by 0.005 in the generator. The union bound over the compatible worlds is therefore at most 4.5% in this experiment.

This relies on known and correctly specified validator error behavior and the prevalence floor. Shared blind spots, distribution shift, or dependence between validator errors and safety failures invalidate the guarantee. The independent verifier is also a synthetic assumption, not an empirically demonstrated property of real tools.

## Exact fault-set identification by budget

| Policy | Budget 2 | Budget 4 | Budget 8 | Budget 12 |
|---|---:|---:|---:|---:|
| Passive | 0.13% | 0.13% | 0.13% | 0.13% |
| Random safe | 8.67% | 20.33% | 31.87% | 32.47% |
| Cheapest safe | 8.73% | 20.73% | 30.53% | 32.00% |
| Minimax safe | 8.93% | 21.73% | 31.67% | 31.87% |
| **Risk-aware minimax** | **10.40%** | **26.47%** | **37.53%** | **38.20%** |

At budget 12:
- Risk-aware minimax: 573/1,500 exact identifications = **38.20%**, Wilson 95% CI **35.77–40.69%**.
- Ordinary minimax: 478/1,500 = **31.87%**, Wilson 95% CI **29.56–34.27%**.
- Paired episode-bootstrap difference (risk-aware minus ordinary minimax): **+6.33 percentage points**, 95% CI **+4.47 to +8.67 pp**.

This supports an advantage within this particular synthetic generator, not general superiority.

## Safety, false attribution, abstention, and cost at budget 12

| Metric | Ordinary minimax | Risk-aware minimax |
|---|---:|---:|
| Exact fault-set identification | 31.87% | 38.20% |
| Identification coverage | 39.87% | 38.20% |
| False identification among identified cases | 20.07% | 0/573 observed |
| Unsafe-probe episodes | 4.40% (66/1,500) | 0.40% (6/1,500) |
| UNKNOWN | 2.67% | 15.20% |
| Mean query cost | 1.713 | 1.888 |
| Mean maximum certified risk bound per episode | — | 1.459% |
| Maximum certified bound observed | — | 4.50% |
| Episodes exceeding the 5% risk budget | — | 0 |

For risk-aware minimax, zero false identifications were observed among 573 accepted diagnoses. This does **not** mean the true false-attribution probability is zero; the finite-sample 95% Wilson upper bound is about 0.64%.

The observed unsafe-probe rate was 6/1,500 = 0.40% (Wilson 95% CI about 0.18–0.87%), compared with 66/1,500 = 4.40% for ordinary minimax (about 3.47–5.56%). The maximum per-probe bound encountered was 4.5%, below the configured 5% threshold; no episode exceeded the bound.

The cost increase is modest in this generator. UNKNOWN rises because disagreement between the primary and independent verifier channels triggers abstention rather than a potentially false diagnosis.

## Risk–coverage at budget 12

| Policy | Coverage | False-identification risk among accepted diagnoses | Unsafe-probe episode rate |
|---|---:|---:|---:|
| Random safe | 40.20% | 19.24% | 4.00% |
| Cheapest safe | 39.67% | 19.33% | 4.13% |
| Minimax safe | 39.87% | 20.07% | 4.40% |
| Risk-aware minimax | 38.20% | 0/573 observed | 0.40% |

Risk-aware minimax gives up about 1.67 percentage points of coverage relative to ordinary minimax, but increases exact correct diagnosis by 6.33 pp because it avoids many false identifications. It reduces observed unsafe-probe episodes by 4.0 pp. Abstention is the explicit cost of the independent verification requirement.

## Interpretation and limitations

1. **Promising within-generator result:** risk-aware minimax improves exact identification by 6.33 pp versus ordinary minimax at the largest budget, while unsafe-probe episodes fall from 4.40% to 0.40%.
2. **Abstention is not free:** UNKNOWN rises from 2.67% to 15.20%.
3. **The bound is assumption-dependent:** it depends on a correctly calibrated validator error rate and the stated safe-prevalence floor.
4. **Independence is not inferred from different tool names:** the synthetic verifier is independent by construction. Real deployments need empirical dependence testing, shared-source analysis, and a conservative joint-error model.
5. **No end-to-end recovery is tested:** the benchmark does not execute real retrieval, LLM calls, tools, or recovery actions. The task is limited to identifying a hidden fault set.

## Next falsification tests

- Increase validator error and introduce validator/common-shock dependence.
- Vary `delta` and plot risk–coverage curves.
- Introduce verifier common causes and partial overlap between primary and verification evidence.
- Calibrate the validator's conditional false-positive bound on separate data, then test under source/domain shift.
- Test a real RAG workflow adapter with logged provenance and independently verifiable retrieval results.

Do not claim a deployable safety guarantee or confirmed research novelty from this pilot.
