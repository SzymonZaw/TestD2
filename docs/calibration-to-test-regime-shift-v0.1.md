# Calibration-to-test regime-shift stress experiment v0.1

## Research question

Does a dependence estimator calibrated on mostly independent historical traces remain safe when deployment shifts to overlapping latent common causes?

## Protocol

- Calibration is generated only under the independent regime.
- Test episodes are generated separately under either independent or overlapping common-cause regimes.
- Five heterogeneous agent reliabilities: 0.90, 0.85, 0.80, 0.75, 0.90.
- The final agent is a noisy derived copy of agent 0, with flip probability 0.125. Since its parent has accuracy 0.90, its expected marginal accuracy is 0.80.
- Calibration labels are randomly masked; pairwise estimates use only jointly labelled observations.
- The policy receives calibration labels and estimated pairwise dependence, but never test-time latent group IDs or test correctness.
- Overlap regime uses two overlapping hidden groups; no group membership is exposed to the policy.
- Methods: naive independence, explicit-root collapse, calibration-based correlation adjustment, and conservative UNKNOWN when no deployment independence certificate exists.
- Paired bootstrap intervals compare unsafe-action indicators on the same test episodes across naive and calibrated methods.

## Interpretation constraints

The independent-to-overlap shift is deliberately adversarial to the estimator. A low estimated correlation on the calibration split cannot establish that deployment evidence is independent. If the calibration regime is not known to cover deployment, the estimator's point estimate is not a safety certificate.

The conservative method abstains in this benchmark because no verified test-time independence certificate is supplied. This is a safety reference point, not a useful task-completion strategy. Its zero unsafe-action rate at zero coverage is not successful recovery.

The root-aware method can collapse the explicitly derived copy, but distinct source roots do not exclude latent common causes. Pairwise correlation also cannot identify every higher-order or asymmetric dependence pattern.

The bootstrap intervals are episode-level paired resamples for the naive-minus-calibrated unsafe-action difference. They quantify Monte Carlo uncertainty under this synthetic generator; they do not prove generalization or causal identification.

## Reproduction

```bash
python -m multiagent_ai.regime_shift_stress --seed-count 5 --calibration-episodes 1000 --test-episodes 1000 --label-fraction 0.9 --overlap-strength 0.8
python -m unittest discover -s tests -p 'test_regime_shift_stress.py' -v
```

## Falsification criteria

The calibration-based method should not be claimed robust if its risk rises materially under the overlap shift, if its calibration estimate is falsely interpreted as proof of independence, or if any apparent safety gain disappears at matched coverage. The next study should add risk-coverage curves, coverage-matched comparisons, multiple shift strengths, and independently annotated real RAG traces.

## Limitations

This is synthetic. It does not evaluate an LLM, live RAG retrieval, human source annotation, or production workflow. The dependence adjustment remains heuristic. The partial-label mechanism is random missingness; real annotation missingness may be informative.
