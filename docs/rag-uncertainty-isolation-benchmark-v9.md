# RAG provenance v9: score discrimination and case-level risk diagnostics

## Question

V8 abstained for all target budgets because no candidate-level score cutoff
satisfied its Wilson-bound calibration rule. V9 diagnoses whether this is
caused by (a) a non-discriminative score, (b) a calibration/test distribution
shift, or (c) a mismatch between candidate-level and case-level risk.

## Data and split

- Calibration and test sets use disjoint graph-family IDs and different seeds.
- Test contains the v4 factorial random-DAG cases plus v6 structural fixtures.
- All graph structures, observed metadata, latent causes, and correctness
  labels are synthetic. No LLM or network calls are made.

## Diagnostics

1. **Score bins:** candidate counts, family counts, unsafe fraction, and a
   one-sided 95% family-cluster bootstrap upper bound for each exact score.
2. **Train/test transfer:** the same bins are reported separately for each
   split, making shifts and non-monotonicity visible.
3. **Candidate-level calibration:** thresholds are selected using pooled
   candidate unsafe risk, but confidence bounds resample whole graph families.
4. **Case-level calibration:** thresholds are selected using the unsafe rate
   among cases that CONTINUE after selecting all eligible candidates under
   that threshold. The entire selected set is evaluated jointly by the oracle.
5. **Held-out risk/coverage:** both calibration variants are frozen and tested
   on held-out families. A family-cluster bootstrap upper bound is reported
   for test unsafe risk among continuations.
6. **Fixed-cutoff comparison:** train and test coverage and case-level risk
   are reported at every score value, without threshold selection.

## Interpretation

Candidate-level and selected-set case-level risk are different estimands.
A candidate-level guarantee does not transfer automatically to a decision
that selects multiple evidence paths. Family resampling preserves dependence
among candidate observations within each generated graph family.

Inspect whether unsafe rates fall monotonically as score decreases and whether
that relationship transfers from train to test. If not, the current score is
not a useful calibration variable in this generator. If candidate-level bins
look useful but case-level risk does not, the failure is in aggregation or
multi-path selection rather than simple candidate ranking.

The bootstrap bounds quantify variation across generated families, not
production uncertainty. Synthetic oracle labels do not establish that the
score can be calibrated on real workflows. Hidden common causes and semantic
errors may remain unobservable. No production-safety, LLM-quality, or novelty
claim follows.
