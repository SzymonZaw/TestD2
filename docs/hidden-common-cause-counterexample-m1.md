# M1: Exact finite counterexample for hidden common-cause ambiguity

## Purpose

M1 isolates a distinction between execution-trace attribution,
safe-continuation analysis, and source-cause diagnosability. It is an exact
finite example, not a benchmark and not evidence of research novelty.

## Worlds

Both worlds produce the same trace:
1. Agent A retrieves document D_A containing claim c.
2. Agent B retrieves document D_B containing claim c.
3. Both agents send c to coordinator C.
4. C returns answer c.

| World | True provenance | Fault set |
|---|---|---|
| shared_root | U -> D_A; U -> D_B | {f_shared_source} |
| independent_roots | U_A -> D_A; U_B -> D_B | {f_source_A, f_source_B} |

The execution observation is identical while the fault sets differ.
With both worlds in a certified-complete hypothesis class, passive diagnosis
must return AMBIGUOUS.

## Exact results expected

- Passive trace only: AMBIGUOUS, two compatible worlds, two fault sets.
- One candidate world but no completeness certificate: UNKNOWN.
- Trusted lineage query returning shared-root edges: IDENTIFIED,
  {f_shared_source}.
- Untrusted lineage query: UNKNOWN.
- No compatible world under a certified-complete class: MODEL_VIOLATION.

Implementation: multiagent_ai/hidden_common_cause_model.py
Tests: tests/test_hidden_common_cause_model.py

## What this establishes

It establishes a model-relative information-theoretic limit: identical
observations cannot distinguish worlds with different fault sets. It also
demonstrates why a finite list containing one candidate is not enough to
claim IDENTIFIED without a completeness guarantee.

It does not establish that DeFA or Safe Continuation fail on their intended
tasks. DeFA may correctly localize an observable decisive event; Safe
Continuation may correctly find a common safe action. M1 asks whether the
underlying source-cause structure is identifiable.

## Critical limitation

The trusted lineage query is idealized: it returns the true provenance
edges. It demonstrates the value of an additional discriminating observation,
not that such a query is always available, trustworthy, or affordable. A next
experiment should add noisy, partial, and adversarial lineage queries.

## Reproducibility

Run:

    python -m unittest discover -s tests -p "test_hidden_common_cause_model.py" -v
    python -m multiagent_ai.hidden_common_cause_model

No LLM calls, external APIs, random sampling, or probabilistic assumptions
are involved.
