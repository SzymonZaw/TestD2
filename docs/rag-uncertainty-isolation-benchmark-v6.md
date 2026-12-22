# RAG provenance benchmark v6: pathwise selective attestation

## Objective

Test whether a contradiction on one candidate evidence path should block a
different candidate path. V6 changes the decision unit from the whole set of
candidates to each candidate's observed provenance ancestry.

## Decision rule

For every candidate supporting node, inspect that node and its observed
ancestors:

- **CONTRADICTED**: any node has invalid status or invalid attestation.
- **UNVERIFIED**: no contradiction is observed, but at least one attestation
  is unavailable.
- **VERIFIED**: all statuses are trusted and all attestations are valid.

A candidate with any non-trusted status is ineligible, including an unknown
status. First reject contradicted/ineligible candidates. If any VERIFIED
candidate remains, select those. Otherwise select eligible UNVERIFIED
candidates. HOLD only if no eligible candidate remains.

A contradicted candidate does not veto an independent alternative. If two
candidates share a contradicted ancestor, that ancestor appears in both
observed lineages and both candidates are rejected. Distinct source identifiers
are not treated as proof of statistical or causal independence.

## Experimental design

- Reuse the v4 five-by-two factorial generator with the same seed and 100
  independent graph families by default.
- Add four paired structural cases per family: independent contradiction plus
  unverified alternative; shared contradicted ancestor; unknown status; and
  multiple independent unverified paths.
- Compare dependency-aware v4, the original global-veto selective-attestation
  v5, pathwise selective-attestation v6, and an oracle upper bound.
- Report overall and scenario-stratified coverage, safe coverage, unsafe
  continuations, false abstentions, and paired family-cluster bootstrap CIs.

## Key hypotheses

1. On independent-conflict cases, v6 should continue using the viable
   unverified alternative where v5 globally abstains.
2. On shared-conflict cases, v6 should reject all candidates dependent on the
   contradicted ancestor.
3. Unknown status must not be conflated with merely unavailable attestation.
4. Hidden common causes remain undetected when absent from observed metadata.

## Limitations

This is a synthetic benchmark. The generator and correctness labels do not
estimate real-world RAG prevalence or semantic correctness. The oracle sees
true lineage, statuses, correctness, and latent common causes; practical
policies do not. Attestation is idealized. Cluster intervals quantify
variation across generated graph families only. No production safety or
novelty claim follows.
