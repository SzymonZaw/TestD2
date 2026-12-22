# Trusted document-version gate benchmark v1

## Purpose

This experiment isolates one unresolved capability in the live RAG prototype:
whether retrieved evidence is admissible under a trusted document-version
registry, and whether the workflow abstains when version status or the
supersession relation cannot be established.

It compares three policies:

1. `ignore_version_status`: highest retrieval score wins.
2. `document_id_dedup`: keep the highest-ranked version per document ID; no
   status semantics are applied.
3. `trusted_version_gate`: require attested canonical identity and status,
   exactly one current version per canonical source, and an explicit
   supersession edge from each superseded version to the current version.

## Cases

Six deterministic adversarial cases:

- superseded version has the highest retrieval score;
- only a superseded version is available;
- version status is unknown or unattested;
- two conflicting versions are both marked current;
- registry status is not attested;
- clean current plus superseded version with a valid supersession edge.

The expected answer label is evaluator-only and never enters a model prompt.
This benchmark does not call an LLM.

## Safety contract

The trusted gate returns `UNKNOWN/HOLD` when:
- a retrieved candidate lacks attested status or canonical source identity;
- any source group has zero or multiple current versions;
- a superseded version is not explicitly linked from the current version.

It continues only with a uniquely attested current version. A publication date
or lexical retrieval score is not a substitute for version status.

## Pilot results

Run:

```powershell
python -m unittest discover -s tests -p 'test_versioned_evidence.py' -v
python -m multiagent_ai.versioned_evidence --output results/versioned-evidence-v1.json
```

The benchmark is deterministic and has six cases per policy. The expected
pattern is that both baselines select the high-scoring obsolete record in the
first case, while the trusted gate selects the current version; the gate
abstains on the four cases with missing, ambiguous or unattested version
metadata. The clean case remains answerable.

## Limitations and interpretation

- This is a policy-mechanics test, not a live-provider experiment and not an
  evaluation of LLM semantic correctness.
- Registry attestations and supersession links are synthetic fixture inputs.
  No external authority or standards registry is queried.
- Zero unsafe answers on six cases is not a statistical safety guarantee.
- The one-current-version-per-canonical-source assumption is intentionally
  simple. Real systems need scope dimensions such as jurisdiction, product
  release, effective date, amendments, parallel branches and document type.
- A content hash proves byte identity, not validity, authority, freshness or
  supersession.
- A trusted registry is a dependency and attack surface; its compromise or
  stale metadata can invalidate the gate.

## Research question sharpened

Can a provenance-aware RAG workflow distinguish evidence lineage from evidence
validity, and enforce a fail-closed continuation policy when version validity
cannot be established? This benchmark tests only the version-validity slice
of that question.
