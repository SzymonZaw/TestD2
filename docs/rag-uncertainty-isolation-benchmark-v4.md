# RAG provenance uncertainty benchmark v4

## Purpose

A synthetic factorial stress experiment comparing four continuation policies on
independent random DAG families under controlled provenance corruption. It is
not an LLM-quality benchmark or a production safety evaluation.

## Design

- Generate independent graph families (default 100), each with 6–14 nodes,
  random acyclic parent relations, 1–3 supporting leaves, and irrelevant noise.
- Reuse each family across five provenance corruption rates: 0%, 5%, 10%, 20%,
  and 40%.
- Cross each corruption rate with independent completeness-attestation coverage
  of 0% and 100%.
- Corruptions include omitted provenance edges and observed status degradation.
- A separate attestation channel marks a node invalid when it detects omitted
  true parent edges. The attested policy requires valid attestations throughout
  the observed supporting ancestry; unavailable attestations cause abstention.
- Compare global_hold, source_isolation, dependency_aware_hold, and
  attested_dependency_aware_hold.
- Bootstrap paired differences by resampling whole graph families, retaining
  all corruption/attestation cells belonging to each sampled family.

## Interpretation

The attestation channel is deliberately idealized: 100% coverage means the
attester sees omitted edges without error. This isolates the value of an
independent completeness signal; it does not demonstrate that a real registry,
signature scheme, or verifier can provide such guarantees. The zero-coverage
condition tests conservative behavior when no attestation is available.

The oracle sees true graph edges, true statuses, correctness labels, and latent
common causes. Policies see observed edges, observed statuses, and attestation
outputs. Hidden common causes remain unidentifiable without additional signals.

## Metrics

Coverage, safe coverage, unsafe continuation count/rates, false abstentions,
factorial cell summaries, structural diversity, and paired family-cluster
bootstrap intervals are reported separately.

## Limitations

All graph structures, labels, and corruption events are synthetic. Factor
levels and family distribution do not estimate production prevalence. The
attestation mechanism is an idealized independent signal. Correctness is not
human-adjudicated. Results do not establish research novelty, real-world
reliability, or deployment safety.
