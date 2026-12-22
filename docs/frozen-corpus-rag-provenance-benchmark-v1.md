# Frozen-corpus RAG provenance benchmark v1.0

**Status:** deterministic synthetic benchmark, implemented as a paired controlled experiment. No live LLM, embedding model, external retrieval service, or human annotation is used.

## Frozen corpus

The benchmark fixes three source lineages:
- manual-A, version 2026-01, publisher-A;
- manual-B, version 2026-02, publisher-B;
- manual-C, version 2026-01, publisher-C.

For each episode, two independent-by-construction source lineages support the hidden correct retention value and one lineage supports the conflicting value. The hidden answer is not passed to any policy. These are synthetic fixture documents, not claims about a real policy or product.

## Paired fault conditions

1. `clean`: one retrieved record per source lineage.
2. `duplicate_copy`: four additional document IDs copy evidence from the third lineage.
3. `derived_copy`: four additional document IDs are explicit derived descendants of the third lineage.
4. `stale_version`: an older version of the third document lineage is retrieved alongside the current version and contradicts it.

Each episode is evaluated by all three methods on exactly the same evidence and hidden truth.

## Compared policies

- **Provenance-blind:** every retrieval record contributes one vote.
- **Document-version deduplication:** at most one vote per (document ID, version). This does not collapse copies published under different document IDs.
- **Ancestry-root deduplication:** traverse the provenance DAG and count at most one vote per common source-origin root. This is a lineage-aware aggregation baseline, not a complete diagnoser.

The experiment explicitly does not equate different source roots with statistical independence. Distinct roots may still share latent upstream causes.

## Metrics

Per condition and policy: exact answer accuracy, wrong-answer rate, mean vote confidence, and mean evidence units. Paired episode-bootstrap intervals are reported for accuracy differences between ancestry-root deduplication and each of the two baselines.

## Reproduction

```bash
python -m unittest discover -s tests -p 'test_rag_provenance_benchmark.py' -v
python -m multiagent_ai.rag_provenance_benchmark --episodes-per-seed 1000 --seed-count 5 --seed-start 41
```

## Interpretation boundary

The source-origin graph is complete and known by construction. Real RAG systems may have missing ancestry, syndication, common upstream datasets, version drift, and retrieval omissions. Results therefore test the mechanism under controlled conditions; they do not establish effectiveness on real LLM workflows or prove a research gap. A positive result is expected under this deliberately adversarial construction and is not, by itself, novelty evidence.


## Pilot report

Results from the 20,000-episode paired run are documented in [frozen-corpus-rag-provenance-results-v1.md](frozen-corpus-rag-provenance-results-v1.md). Interpret these only as a controlled proof-of-mechanism under complete synthetic source lineage.
