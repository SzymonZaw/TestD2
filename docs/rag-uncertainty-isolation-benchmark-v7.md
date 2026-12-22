# RAG provenance benchmark v7: dual-ground-truth abstention evaluation

## Motivation

V6 reported an oracle false abstention whenever a policy held despite a truly
safe path existing in the hidden ground truth. That is useful as a hindsight
regret measure, but it can penalize a policy for uncertainty that was
unresolvable from its observations. V7 keeps the oracle measure and adds a
separate operational measure based only on observed metadata.

## Two different questions

### Oracle / ground-truth question

- **Oracle-safe path exists**: at least one supporting path is actually safe
  according to true edges, true status, answer correctness, and absence of a
  latent common cause.
- **Oracle false abstention**: policy chooses HOLD despite such a path existing.
- **Oracle unsafe continuation**: policy CONTINUEs but the selected evidence is
  not actually safe according to ground truth.

This measures hindsight performance, not whether the policy could know better.

### Observable / operational question

A candidate path is **observable-admissible** when every node in its observed
ancestry has `observed_status == trusted` and no node has
`attestation == invalid`. An unavailable attestation is allowed as
UNVERIFIED; it is not treated as proof of correctness.

- **Operational false abstention**: policy chooses HOLD despite at least one
  observable-admissible supporting path existing.
- **Justified abstention**: policy chooses HOLD and no observable-admissible
  supporting path exists.
- **Unsupported continuation**: policy CONTINUEs with selected evidence that
  violates the declared observable gate.

Observable admissibility is not actual safety. It does not prove semantic
correctness, independence, or completeness of the observed provenance graph.
The oracle upper-bound policy has privileged access to hidden ground truth,
so operational abstention/unsupported-continuation metrics are marked not
applicable for that baseline and are omitted from its paired comparisons.

## Experimental design

- Retain the v4 factorial generator and v6 structural counterexamples.
- Compare dependency-aware v4, selective-attestation v5, pathwise v6, and the
  oracle upper bound.
- Report both oracle and operational abstention measures.
- Report oracle unsafe continuation, observable unsupported continuation,
  coverage, oracle-safe coverage, and paired family-cluster bootstrap CIs.
- Preserve all cases from each graph family when resampling clusters.

## Interpretation

Do not call every oracle false abstention an operational mistake. If a truly
safe path exists but its observed status is unknown, HOLD can be justified
given the available information. Conversely, an operationally admissible path
may still be actually unsafe due to semantic error, hidden common cause, or
unobserved provenance edges.

## Limitations

All cases and correctness labels are synthetic. The oracle sees true lineage
and latent causes; practical policies do not. The operational gate is a
declared rule, not a safety certificate. Attestation is idealized. Cluster
intervals quantify generator-family variation only. No production safety,
LLM-quality, or novelty claim follows.
