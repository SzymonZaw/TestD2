# M2: Diagnosis with incomplete, false, and correlated provenance queries

## Purpose

M2 extends M1. It asks whether additional lineage observations identify a
fault set when the query channel can omit edges, invent edges, or share a
latent failure across repeated calls. This is a deterministic finite fixture,
not a statistical benchmark or production safety guarantee.

## Worlds

Both worlds have the same five-event execution trace:

- shared_root: U -> D_A and U -> D_B; fault set {f_shared_source}
- independent_roots: U_A -> D_A and U_B -> D_B; fault set {f_source_A, f_source_B}

## Joint query-channel semantics

The channel model lists all query batches each world may produce.

| Scenario | Observation | Compatible worlds | Diagnosis |
|---|---|---|---|
| Complete registry | Correct lineage for one query | shared only | IDENTIFIED |
| Incomplete registry | Empty lineage response | both | AMBIGUOUS |
| False source-identity edge | Fabricated common-root edges | both | AMBIGUOUS |
| Correlated registry failure | Same fabricated response on two calls | both | AMBIGUOUS |
| Uncertified channel model | Any response | not safely enumerable | UNKNOWN |

Repeated calls are represented as one joint batch. The model does not
assume conditional independence or multiply repeated reports as independent
evidence.

## False-identification baseline

The function naive_exact_lineage_diagnosis deliberately treats reported
edges as ground truth. In the false-edge scenario it returns IDENTIFIED for
the shared-root world. The robust diagnosis, which includes the known
source-identity failure mode, returns AMBIGUOUS because the independent-root
world can produce the same report.

This is a constructed counterexample to the unsafe assumption that a
lineage response is exact. It is not a measured false-identification rate.

## Modelling boundary

The channel allowed-output relation must itself be complete. If an unmodelled
failure mode exists, the correct status is UNKNOWN, not a confident diagnosis.
The model represents explicit bounded failure modes; it does not learn them
from data.

## Reproducibility

    python -m unittest discover -s tests -p "test_uncertain_provenance_queries_m2.py" -v
    python -m multiagent_ai.uncertain_provenance_queries_m2

No LLM calls, external APIs, randomness, or probabilistic independence
assumptions are involved.
