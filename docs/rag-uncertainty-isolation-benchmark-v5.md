# RAG provenance uncertainty benchmark v5: selective attestation

## Purpose

V5 tests whether attestation can be required selectively, rather than requiring
a valid attestation for every supporting lineage node. It compares the three
v4 baselines, a selective-attestation policy, and an oracle upper bound.

## Policy semantics

Each candidate supporting lineage is classified as:

- **VERIFIED**: every node on the observed lineage has trusted status and a
  valid independent completeness attestation.
- **UNVERIFIED**: no contradiction is visible, but at least one attestation is
  unavailable (or a status is unknown).
- **CONTRADICTED**: an invalid status or invalid attestation appears on the
  observed supporting lineage.

The selective policy applies these rules:

1. Prefer and use only VERIFIED supporting paths when at least one exists.
2. If a contradiction exists and no VERIFIED path remains, HOLD. An
   unverified alternative is not sufficient after a contradiction.
3. If no contradiction is observed, fall back to dependency-aware selection.
   This avoids treating missing attestation alone as proof of corruption.

The fallback is an explicit risk-coverage assumption. It does not certify
lineage completeness. Silent omitted edges without an attestation signal may
remain undetected.

## Experimental design

- Reuse the v4 hierarchical factorial generator: 100 independent graph
  families by default.
- Five corruption rates: 0%, 5%, 10%, 20%, 40%.
- Two attestation coverage levels: 0% and 100%.
- Five policies, including an oracle upper bound.
- Paired family-cluster bootstrap intervals preserve all factor cells within
  each sampled graph family.
- Report coverage, safe coverage, unsafe continuation rates, false
  abstentions, factorial results, and structural diversity.

## Oracle

The oracle sees true provenance edges, true node status, answer correctness,
and latent common causes. It is an unattainable reference bound, not a deployable
policy. The oracle can still abstain when no truly safe support exists.

## Limitations

All graph families, fault labels, and corruption events are synthetic.
Attestation is idealized; real verifier error, compromise, and correlated
failure need separate experiments. Hidden common causes remain unidentifiable
without external signals. Generated correctness is not human-adjudicated.
Results do not establish production safety, prevalence, or research novelty.
