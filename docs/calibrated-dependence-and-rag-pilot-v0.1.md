# Calibrated dependence and RAG trace pilot v0.1

## Scope

This extension replaces the privileged latent-cause oracle with a calibration-only estimator, adds overlapping latent cause groups, repeated seeds with episode-bootstrap intervals, and a conservative adapter for explicit RAG trace provenance.

This is a synthetic methodology pilot. It does not claim that a real RAG corpus already contains verified canonical source lineage.

## Estimator

A separate labelled calibration split is used. For each agent pair, the estimator computes empirical Pearson correlation between correctness indicators, averages positive pairwise correlations, and adds an approximate screening margin 1.96 / sqrt(N - 3), capped at 0.95.

The policy does not see calibration labels or latent group memberships at test time. If the calibration split is too small, the estimate is UNKNOWN and the policy abstains.

For estimated dependence rho, the decision likelihood uses the power exponent n_eff / n = 1 / (1 + (n - 1) rho). This is a transparent heuristic, not a fully specified joint Bayesian model and not causal discovery.

## Overlapping latent causes

Five agents have distinct source roots. Two hidden common-cause groups overlap at agent 2: (0,1,2) and (2,3,4). Agents with multiple memberships choose one group-level correctness shock per episode with probability controlled by the common-cause strength; otherwise they draw an independent correctness outcome. Every agent retains the same marginal target accuracy in expectation.

Latent group membership is generator/evaluator metadata only. The estimator receives only historical votes and ground truth in the calibration split.

## Repeated-seed protocol

Calibration and test episodes use separate deterministic random streams for every seed/regime. The runner reports per-agent marginal accuracy, coverage, unsafe-action rate, selective accuracy, UNKNOWN rate and percentile bootstrap intervals for unsafe-action rate. Bootstrap resamples test episodes within the pooled seed/regime/method result.

A paper-quality study should use more seeds, preregister sample sizes, report paired bootstrap intervals for method differences, and control coverage/action cost when comparing safety.

## RAG trace adapter

The adapter accepts normalized JSON traces with steps[].retrievals[]. Each evidence record may include evidence_id, canonical_source_id, source_version, attested and derived_from.

It verifies only explicit IDs, versions, attestations and derivation edges. Missing metadata, duplicate IDs, unresolved parents and cycles prevent a VERIFIED_LINEAGE result. Distinct roots are never described as statistically independent; hidden common causes remain possible.

This is an integration boundary, not a claim that the current TraceElephant corpus supplies those fields. The existing TraceElephant audit found candidate URLs and partial tool-call links but did not validate canonical source/version/claim ancestry. Until manual annotation or another dataset provides those ground-truth fields, real-corpus provenance evaluation remains blocked.

## Reproduction

Run the following from the repository root:

    python -m multiagent_ai.correlated_evidence_advanced --seed-count 5 --calibration-episodes 1000 --test-episodes 1000 --bootstrap-samples 1000
    python -m unittest discover -s tests -p "test_correlated_evidence_advanced.py" -v

## Limitations and falsification

- Pairwise correlations may not identify higher-order or asymmetric dependence.
- The approximate margin is not a distribution-free guarantee.
- The power-likelihood policy may be miscalibrated under non-exchangeable dependence.
- A low unsafe-action rate caused by low coverage is not sufficient; report coverage and selective accuracy together.
- The synthetic generator is not a substitute for RAG replay or human-verified source lineage.
- The estimator's contribution is not established until it beats baselines across repeated seeds at matched coverage and on independently annotated real traces.
