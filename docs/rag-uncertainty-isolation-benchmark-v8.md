# RAG provenance benchmark v8: held-out risk/coverage calibration

## Purpose

V8 tests whether an observable uncertainty proxy can be calibrated on one set
of synthetic graph families and transferred to disjoint test families. It does
not choose a universally best policy; it reports the risk/coverage trade-off
for several predeclared risk budgets.

## Split and policies

- Calibration and test sets are generated with different seeds and disjoint
  graph-family IDs.
- The test set contains the v4 factorial random-DAG cases plus v6 structural
  counterexamples. Structural fixtures are test-only and never used to tune
  thresholds.
- Baseline: pathwise selective-attestation v6.
- Calibrated policies: target candidate-level oracle unsafe fractions of 5%,
  10%, and 20%.

## Observable candidate score

For each supporting candidate, inspect its observed provenance ancestry.
Candidates with any non-trusted observed status or explicitly invalid
attestation are ineligible. For eligible paths, the score is the fraction of
lineage nodes whose attestation is unavailable.

This is an observable uncertainty proxy. It is not a probability that the
answer is wrong. In particular, a score of zero does not rule out semantic
errors or hidden common causes.

## Calibration rule

For each target risk, choose the largest cumulative score cutoff whose
candidate-level unsafe fraction on the calibration split has a Wilson 95%
upper confidence bound no greater than the target. Require a minimum number of
candidate observations. If no cutoff qualifies, the threshold is -1 and the
policy abstains on every candidate.

The learned cutoff is then frozen and evaluated on the independent test split.
Paired comparisons use a family-cluster bootstrap on test graph families.

## Metrics

Report coverage, oracle-safe coverage, oracle unsafe continuations, unsafe
rate among continuations, oracle false abstentions, and paired differences
against v6. Also retain per-target calibration sample size, unsafe count, and
Wilson upper bound.

## Critical interpretation caveat

The calibration labels are synthetic oracle labels. This experiment tests
split discipline and the behavior of a proposed calibration procedure; it
does not demonstrate that the score can be calibrated from real-world
operational data. Candidate-level calibration does not guarantee case-level
risk control when multiple candidates are selected. Candidate observations
within a graph family are dependent; the Wilson calculation is a simple
screening rule, while held-out policy comparisons use family-cluster
bootstrap intervals.

All graph structures, status/correctness labels, and latent common causes are
synthetic. Attestation availability is not a calibrated probability. Hidden
common causes and semantic errors may be unobservable. Results do not establish
production safety, LLM quality, or research novelty.
