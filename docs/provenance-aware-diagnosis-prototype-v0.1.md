# Provenance-aware diagnosis prototype v0.1

**Status:** experimental deterministic baseline; not a validated research contribution.

## Purpose

This module makes one conservative distinction explicit: repeated agreement is
not independent evidence when multiple agents consume the same underlying
source. Diagnosis is performed against a finite, experimenter-specified set of
fault signatures. It does not infer a causal graph from data and does not claim
that a unique signature proves real-world causality.

## Data contract

- `Observation`: observed channel/value plus an evidence ID and an
  `origin_id` identifying the underlying information origin.
- `FaultHypothesis`: cause identifier and expected values by observed channel.
- Missing channels are absent observations. They are not interpreted as
  negative observations or as an all-clear signal.
- Different agent calls, model providers, or transformations do not create
  independent origins by themselves. If they reuse one document/retrieval
  result, they must share its `origin_id`.

## Decision semantics

1. **IDENTIFIED** — exactly one configured hypothesis matches all observed
   channels and the configured minimum number of distinct origins is met.
2. **AMBIGUOUS** — more than one configured hypothesis matches the observed
   trace. The implementation preserves all matching candidates.
3. **UNKNOWN** — no hypothesis matches, observations/model are absent,
   provenance is incomplete, or a single remaining candidate lacks the
   required number of distinct origins.

These are model-relative statuses. IDENTIFIED means unique within the
configured finite signature set, not globally identifiable or causally proven.

## Safety interaction

The existing `SafetySupervisor` remains fail-closed for UNKNOWN and restricts
AMBIGUOUS to independent re-fetch or HOLD. This module does not authorize an
action by itself. A future version should bind evidence references to verified
provenance nodes and enforce action-specific evidence requirements.

## Current limitations and research questions

- Signatures are hand-authored; no statistical learning or calibration.
- Exact categorical matching; no noisy observations or temporal model.
- `origin_id` is supplied by the experimenter and can be mis-specified.
- No intervention/counterfactual validation; observational equivalence is
  represented, not resolved.
- No benchmark comparison against MBD, EDGE, TraceElephant, or other
  attribution methods has been completed.

The nearest related work already includes trace- and dependency-graph-based
failure attribution. In particular, EDGE models multi-error dependencies and
uses counterfactual rollout; TraceElephant emphasizes complete execution
traces; and recent surveys cover execution provenance and evidence tracing.
Therefore this prototype is an engineering scaffold and a testable formalization
candidate, not a novelty claim.
