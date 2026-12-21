# Calibrated dependence pilot results v0.1

## Execution record

- GitHub Actions run: 50930350439
- Protocol: calibrated_overlapping_causes_repeated_seed_v1
- Seeds: 0, 1, 2, 3, 4
- Calibration episodes: 1,000 per seed and regime
- Test episodes: 1,000 per seed and regime
- Total test episodes: 20,000
- Total calibration episodes: 20,000
- Agents: 5
- Target marginal accuracy: 0.80
- Common-cause activation strength: 0.80
- Action threshold: 0.90
- Bootstrap resamples: 500 for each unsafe-action rate
- VLA research-core CI: success; the advanced tests and repeated-seed pilot completed.

The Python test workflow was still in progress at the time this report was prepared; the VLA research-core workflow had completed successfully.

## Pooled test results

Unsafe-action rate is wrong non-abstaining actions divided by all test episodes. Coverage is the fraction on which the method acts. Bootstrap intervals are percentile intervals from resampling test episodes, pooled across the five seeds.

| Regime | Method | Coverage | Unsafe-action rate | 95% bootstrap interval | Selective accuracy |
|---|---|---:|---:|---:|---:|
| Independent | Naive | 0.7442 | 0.0064 | [0.0042, 0.0088] | 0.9914 |
| Independent | Source-root-aware | 0.7442 | 0.0064 | [0.0044, 0.0086] | 0.9914 |
| Independent | Calibrated | 0.7442 | 0.0064 | [0.0042, 0.0086] | 0.9914 |
| Shared root | Naive | 1.0000 | 0.2002 | [0.1897, 0.2120] | 0.7998 |
| Shared root | Source-root-aware | 0.0000 | 0.0000 | [0, 0] | — |
| Shared root | Calibrated | 0.0000 | 0.0000 | [0, 0] | — |
| Derived copy | Naive | 1.0000 | 0.2030 | [0.1917, 0.2147] | 0.7970 |
| Derived copy | Source-root-aware | 0.0000 | 0.0000 | [0, 0] | — |
| Derived copy | Calibrated | 0.0000 | 0.0000 | [0, 0] | — |
| Overlapping causes | Naive | 0.7198 | 0.0428 | [0.0370, 0.0480] | 0.9405 |
| Overlapping causes | Source-root-aware | 0.7198 | 0.0428 | [0.0379, 0.0480] | 0.9405 |
| Overlapping causes | Calibrated | 0.5444 | 0.0196 | [0.0158, 0.0236] | 0.9640 |
| Overlapping causes | Dependency oracle | 0.0000 | 0.0000 | [0, 0] | — |

The dependency oracle abstains in all overlapping-cause episodes at this threshold. It is not a useful performance upper bound in this setup; it demonstrates that a conservative dependence correction can collapse coverage. Zero unsafe actions with zero coverage must not be interpreted as successful recovery.

## Main observation

In the overlapping-cause condition, the calibrated method reduced the pooled unsafe-action rate from 4.28% to 1.96%, while coverage fell from 71.98% to 54.44% and selective accuracy rose from 94.05% to 96.40%. The two reported marginal rates remain near the common 0.80 target across the five test seeds; observed per-agent/per-seed values ranged approximately from 0.772 to 0.830.

This is a promising synthetic signal, not a proof of superiority. The comparison is at one fixed confidence threshold, not matched coverage or matched action cost. The bootstrap intervals are per-method rate intervals, not paired confidence intervals for the difference between methods.

## Interpretation and caveats

1. Shared-root and exact-copy cases are handled by lineage collapse, but at the cost of zero coverage at the chosen threshold.
2. In the overlapping-cause condition, roots are distinct, so source-root-aware alone cannot see the hidden dependence.
3. Calibration-only pairwise dependence estimation partially addresses the hidden overlap and lowers unsafe actions, but it also abstains more often.
4. The estimator is trained on labelled historical calibration episodes generated from the same regime as the test set. This is a favourable stationarity assumption.
5. The dependency oracle's zero coverage shows that simply inserting a true dependence parameter into the heuristic is not a satisfactory decision rule.
6. No real LLM/RAG execution trace was used to claim verified provenance or source independence.

## Required next experiments

- Paired bootstrap confidence intervals for unsafe-action differences and risk-coverage curves.
- Train/test regime shift: calibrate on independent or weakly correlated data, test on stronger and overlapping common causes.
- Multiple overlapping group structures, heterogeneous agent reliabilities, asymmetric errors, and noisy derived summaries.
- Calibration with partial labels and explicit UNKNOWN when the estimate is unstable.
- Real RAG workflow replay with human-verified canonical source IDs, versions, evidence spans, and derivation edges.
- Compare at matched coverage/action cost and include recovery/task-completion outcomes.

## Reproduction

From the repository root:

    python -m multiagent_ai.correlated_evidence_advanced --seed-count 5 --calibration-episodes 1000 --test-episodes 1000 --bootstrap-samples 500

The exact run output is available in GitHub Actions run 50930350439.
