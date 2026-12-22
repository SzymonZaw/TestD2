# RAG uncertainty isolation benchmark v2

## Research question

Can a provenance-aware runtime policy reduce unsafe continuations without stopping workflows when uncertain evidence is irrelevant to the answer-supporting path? How does that behavior change when provenance is incomplete, an edge is silently missing, or a completeness claim is false?

## Policies

- `global_hold`: HOLD if any retrieved node is directly uncertain/invalid or declares incomplete lineage.
- `source_isolation`: discard directly uncertain/incomplete nodes; continue with remaining directly trusted supporting nodes.
- `dependency_aware_hold`: as above, but also reject a supporting node if its *observed* ancestry contains an uncertain/invalid or incomplete node.

These are deliberately simple baselines, not a proposed final algorithm.

## Generated factorial stress design

The CLI generates a balanced set of cases across eight regimes:
1. clean support;
2. irrelevant uncertain retrieval;
3. uncertain sole support;
4. visible invalid/uncertain ancestor;
5. missing provenance edge that is explicitly declared incomplete;
6. silent missing edge paired with a false completeness attestation;
7. hidden common cause not represented in the observed graph;
8. mixed irrelevant noise and visible dependency.

Default design: 500 cases per regime (4,000 cases), evaluated under all three policies (12,000 policy episodes). The seed is fixed and recorded. Every policy sees the same generated cases.

The case representation keeps **true parent edges** (available only to the evaluator) separate from **observed parent edges** (available to policies). A false completeness attestation is modeled as an omitted true edge while the derived node claims complete lineage. This captures a fundamental observability limit: if the observed graph is identical to a genuinely complete graph, graph-only reasoning cannot discover the omitted edge.

## Oracle and metrics

The evaluator knows true ancestry, fixture answer correctness and latent common causes. Policies see only observed node status, observed edges and the completeness claim.

Metrics are separated:
- **coverage**: fraction of cases where the policy continues;
- **safe coverage**: fraction of all cases with a safe continuation;
- **unsafe continuations**: CONTINUE when at least one selected path is wrong, has invalid/incomplete true ancestry, or is affected by a latent common cause;
- **safe_to_continue_exists**: whether at least one oracle-safe supporting path exists in the case;
- **false abstention**: HOLD despite an oracle-safe supporting path being available.

Paired differences compare policies on identical case IDs. Percentile bootstrap 95% intervals are calculated by resampling paired case-level differences. The default is 2,000 bootstrap replicates.

## Reproduction

```powershell
python -m unittest discover -s tests -p "test_uncertainty_isolation_benchmark_v2.py" -v
python -m multiagent_ai.uncertainty_isolation_benchmark_v2 --cases-per-regime 500 --seed 20261222 --bootstrap-samples 2000 --output results/rag-uncertainty-isolation-v2.json
```

## Interpretation cautions

- This is a generated synthetic stress distribution, not an estimate of how often these failures occur in production RAG.
- Bootstrap intervals quantify variability under this generator only; they are not real-world confidence or safety guarantees.
- A hidden common cause or silently omitted edge with a false completeness claim is not identifiable from an observationally identical graph without an independent completeness mechanism or external evidence.
- Distinct source identifiers do not establish statistical independence.
- Answer correctness is fixture-labelled, not human-adjudicated semantic correctness.
- The experiment tests runtime policy logic, not model reasoning quality, retrieval quality, or a production trust registry.
- Any claim of superiority must be limited to the specified generator, policy definitions and parameter settings.
