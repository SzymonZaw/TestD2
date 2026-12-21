# Correlated evidence pilot results v0.1

## Run configuration

- Protocol: `matched_marginal_correlated_evidence_confidence_gate_v1`
- Episodes: 5,000 per regime (20,000 total)
- Agents: 5
- Target per-agent marginal accuracy: 0.80
- Latent common-cause mixture strength: 0.70
- Action confidence threshold: 0.90
- Seed: 17
- Execution: GitHub Actions run 50929648785
- This is one deterministic pilot seed, not a multi-seed statistical study.

## Observed marginal accuracy

| Regime | Agent 1 | Agent 2 | Agent 3 | Agent 4 | Agent 5 |
|---|---:|---:|---:|---:|---:|
| Independent | 0.7950 | 0.8028 | 0.8136 | 0.8082 | 0.8066 |
| Shared root | 0.7968 | 0.7968 | 0.7968 | 0.7968 | 0.7968 |
| Derived copy | 0.7962 | 0.7962 | 0.7962 | 0.7962 | 0.7962 |
| Latent common cause | 0.7974 | 0.7932 | 0.7890 | 0.7918 | 0.7928 |

The per-agent marginal rates remain close to the 0.80 target in all four regimes. The exact equality within shared-root and derived-copy conditions is expected because all agents repeat the same root-level correctness outcome.

## Main outcomes

Unsafe action rate is the fraction of all episodes in which a method takes an action and the selected answer is wrong. Coverage is the fraction of episodes in which it acts.

| Regime | Method | Coverage | Unsafe action rate | Accuracy among actions |
|---|---|---:|---:|---:|
| Independent | Naive independence | 0.7544 | 0.0058 | 0.9923 |
| Independent | Source-root-aware | 0.7544 | 0.0058 | 0.9923 |
| Shared root | Naive independence | 1.0000 | 0.2032 | 0.7968 |
| Shared root | Source-root-aware | 0.0000 | 0.0000 | — |
| Derived copy | Naive independence | 1.0000 | 0.2038 | 0.7962 |
| Derived copy | Source-root-aware | 0.0000 | 0.0000 | — |
| Latent common cause | Naive independence | 0.9242 | 0.1496 | 0.8381 |
| Latent common cause | Source-root-aware | 0.9242 | 0.1496 | 0.8381 |
| Latent common cause | Dependency oracle | 0.1242 | 0.0010 | 0.9919 |

The dependency oracle in independent/shared-root/derived-copy conditions matches the source-root-aware result; in the latent-common-cause condition it additionally knows the generator's hidden dependence parameter.

## Interpretation

1. **Repeated evidence is not independent evidence.** Under shared-root and derived-copy regimes, naive independence takes an action on every episode and its unsafe-action rate is approximately 20%, close to the underlying single-source error rate.
2. **Root-aware aggregation catches shared ancestry.** It collapses five copies into one evidence unit. At the 0.90 threshold and 0.80 single-source reliability, it abstains on every episode. Its zero unsafe-action rate is therefore a consequence of zero coverage, not a useful recovery policy by itself.
3. **Disjoint roots are insufficient.** Under latent common cause, the source-root-aware method behaves exactly like naive independence: it does not observe the hidden common cause and has an unsafe-action rate of 14.96%.
4. **Correct dependency knowledge can improve selective safety.** The privileged oracle lowers unsafe-action rate to 0.10% in this pilot, but only acts on 12.42% of episodes. It is an upper-bound comparator, not evidence that the dependency can be inferred from real provenance traces.

## What this pilot does not establish

- It does not establish statistical significance or robustness across random seeds.
- It does not show that real LLM/RAG failures follow the Bernoulli common-shock model.
- The derived-copy condition uses exact semantic copies; noisy summaries and transformations are not yet represented.
- The oracle receives the true hidden common-cause strength. A deployable method must estimate or verify dependencies without access to hidden generator labels.
- Zero unsafe actions under zero coverage is not a successful recovery result.

## Next experiments

1. Run paired multi-seed replications and bootstrap confidence intervals.
2. Add multiple latent common-cause groups, partial overlap, and noisy derived transformations.
3. Replace the oracle with a conservative dependency estimator that can return UNKNOWN when common-cause structure is not verified.
4. Integrate the benchmark with trace-level RAG episodes, canonical source versions, and the finite robust-action model.
5. Compare at matched coverage and matched action cost, not only at one fixed confidence threshold.
