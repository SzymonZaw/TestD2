# Frozen-corpus RAG provenance benchmark — pilot results v1.0

**Execution:** GitHub Actions run 50941767889, commit `2e237945664d3dbe5c05c6f466fdd9c706f10b26`.
**Artifact:** `frozen-corpus-rag-provenance`, artifact ID `17497363079`.
**Status:** completed benchmark step and uploaded JSON report. Python test suite for the same commit also completed successfully. The wider research-core workflow was still running when this report was prepared.

## Design

- 5 seeds (41–45), 1,000 episodes per seed and condition.
- 4 conditions: clean, duplicate-copy amplification, derived-copy amplification, stale-version retrieval.
- 5,000 paired episodes per condition; 20,000 paired episodes total.
- Three policies see the same evidence in every episode:
  1. provenance-blind vote over retrieval records;
  2. deduplication by (document ID, version);
  3. deduplication by common source-origin root found by traversing the provenance DAG.
- Hidden answer labels are not included in policy inputs.
- Paired episode bootstrap with 1,000 resamples for accuracy differences.

## Results

Exact answer accuracy:

| Condition | Provenance-blind | Document-version dedup | Ancestry-root dedup |
|---|---:|---:|---:|
| Clean | 100.00% | 100.00% | 100.00% |
| Duplicate copies | 0.00% | 0.00% | 100.00% |
| Derived copies | 0.00% | 0.00% | 100.00% |
| Stale version | 49.66% | 49.66% | 100.00% |

Paired accuracy differences for ancestry-root deduplication:

| Condition | vs provenance-blind | vs document-version dedup |
|---|---:|---:|
| Clean | 0.00 pp [0.00, 0.00] | 0.00 pp [0.00, 0.00] |
| Duplicate copies | +100.00 pp [100.00, 100.00] | +100.00 pp [100.00, 100.00] |
| Derived copies | +100.00 pp [100.00, 100.00] | +100.00 pp [100.00, 100.00] |
| Stale version | +50.34 pp [49.00, 51.82] | +50.34 pp [48.94, 51.80] |

The intervals are paired bootstrap percentile intervals in percentage points. In copy-amplification cells, all generated episodes have the same direction of effect by construction, hence degenerate intervals.

## Interpretation

The experiment demonstrates a narrow mechanism: when multiple retrieved records descend from one erroneous source lineage, counting each record or each distinct document ID can amplify one underlying error. Collapsing evidence by the common ancestry root removes that amplification in this generator. It also collapses two versions of the same source lineage in the stale-version condition.

This is not evidence that ancestry-root deduplication is universally correct. The benchmark gives the method a complete, accurate source-origin DAG. Real corpora may have missing or incorrect lineage, multiple independent claims within one source, common causes across nominally distinct roots, or source updates that should not be collapsed. A source root is an evidence-provenance unit, not a proof of statistical independence or truth.

The 100% accuracy in the ancestry-aware cells is an expected consequence of the deliberately constructed 2-correct-roots versus 1-incorrect-root setup and the injected copy mechanism. It must not be presented as real-world system accuracy or as a novel diagnosis algorithm.

## What this does and does not establish

**Established in this pilot:** the code constructs a typed provenance DAG, preserves parent links through copied/derived and stale-version records, computes ancestry roots by graph traversal, and passes the paired benchmark smoke/test path in CI.

**Not established:** effectiveness on live RAG systems, correctness of inferred provenance for web documents, calibrated statistical independence, causal fault diagnosis, safe runtime reconfiguration, or a confirmed research gap.

The next meaningful test is a real or independently annotated corpus where lineage is not handed to the method, with incomplete/misleading provenance and multiple claims per source. Until then this is a controlled proof-of-mechanism, not empirical validation of a deployed workflow.
