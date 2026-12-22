# Instrumented local RAG workflow and provenance benchmark v0.1

**Status:** deterministic research prototype; no live LLM, external retrieval service, or human annotation.

## Purpose

This prototype creates controlled RAG execution traces with explicit lineage from canonical document versions through chunks, retrieval events, an extracted claim, and deterministic researcher/verifier/coordinator stages. It is intended to test whether the instrumentation captures the provenance facts needed by the proposed diagnosability study.

## What is recorded

- canonical document ID, version, publisher/origin group, content SHA-256;
- chunk IDs, exact character offsets, chunk hashes and document-version parent;
- query hash, retrieval rank and lexical score;
- claim hash and the retrieval events from which it was assembled;
- explicit agent-stage nodes and their parent dependencies;
- document-version ancestry computed by graph traversal;
- injected duplicate, derived-copy and stale-version events;
- fail-closed policy result while diagnosis remains UNKNOWN.

The implementation does not equate different document IDs with independent sources. The `origin_id` is a declared common-origin grouping variable. A real deployment would need authenticated source identity, version resolution, retrieval receipts, and evidence-span validation.

## Controlled fault interventions

- `duplicate_evidence`: inserts a second retrieval event whose ancestry points to the same chunk.
- `derived_copy`: inserts a derived evidence node with an explicit parent link to the original chunk.
- `stale_version`: promotes a retrieved version whose label is not `latest` or `current`, if one is available.

These are instrumentation tests, not realistic estimates of fault prevalence. The deterministic sentence-union claim extractor is a stub, not an LLM.

## Safety boundary

The prototype sets diagnosis to UNKNOWN because it has no validated diagnosis algorithm. The existing safety supervisor therefore blocks continuation and returns HOLD. This is intentionally conservative; it does not assert that HOLD is safe in every real workflow.

## Reproduction

```bash
python -m unittest discover -s tests -p 'test_rag_workflow.py' -v
python -m multiagent_ai.rag_workflow_cli
```

## Limitations and next validation

1. Lexical retrieval is deliberately simple and does not model embedding retrieval or reranking.
2. Exact character spans are available because the corpus is local and immutable during a run; external connectors must capture authoritative offsets and content hashes.
3. Origin groups are supplied metadata, not inferred truth. Shared upstream authorship or syndicated content must be independently resolved.
4. The current fault injections cover duplication, explicit derivation and stale versions, but not realistic LLM hallucination, partial evidence corruption, adversarial documents, or latent provider failures.
5. No statistical independence is inferred from disjoint root IDs.
6. No empirical claim about real LLM/RAG performance follows from this deterministic harness.

The next experiment should use a frozen, versioned document corpus and compare provenance-blind versus ancestry-aware diagnosis under paired fault injections, with hidden fault labels kept out of the model-visible trace. A real provider adapter can be added later behind the existing opt-in provider interface.
