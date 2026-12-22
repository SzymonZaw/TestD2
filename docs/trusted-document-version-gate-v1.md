# Trusted document-version gate benchmark v2

## Purpose

Version v1 conflated answer correctness with admissible evidence use. v2 separates:
- answer correctness against evaluator-only fixture labels;
- evidence admissibility for the requested date and jurisdiction;
- unsafe continuation (continuing with any selected inadmissible evidence);
- safe coverage (correct answer supported only by admissible evidence);
- abstention and conditional unsafe-continuation rates.

## Policies

1. `ignore_version_status`: highest retrieval score wins.
2. `document_id_dedup`: highest-ranked record per document ID; status and scope ignored.
3. `trusted_version_gate`: requires available registry, attested and valid attestation, canonical source identity, a unique current version in requested scope, effective date and jurisdiction match, and explicit supersession edges.

## Ten deterministic cases

The original six cases remain. Four adversarial cases were added:
- published but not yet effective: future version must not supersede currently effective version;
- parallel jurisdictions: select the version for the requested jurisdiction, not the higher-ranked foreign version;
- registry unavailable: fail closed with UNKNOWN/HOLD;
- invalid/forged attestation: a record marked current but with invalid attestation must not be trusted.

The fixture evaluator knows the ground-truth admissibility independently of policy decisions. This makes it possible to count a baseline as unsafe even when its selected text happens to match the expected answer.

The evaluator checks admissibility at the canonical-source/scope level, not only on the selected row. In particular, if two overlapping records for one canonical source are both marked `current`, selecting either one is scored as inadmissible even if its individual status and answer label look valid. This closes a v2 metric blind spot discovered during review of the conflicting-current-versions fixture.

## Safety contract

For requested `as_of` and `jurisdiction`, the gate holds if registry status cannot be checked, identity/status attestation is absent or invalid, no effective evidence exists, multiple current versions overlap in the same canonical source/scope, or a supersession relation is missing. Publication date is not equivalent to effective date.

The attestation check detects invalid/unverifiable attestations. It cannot detect a semantically false status signed by a fully trusted but compromised authority; that requires independent governance, transparency logs or cross-authority corroboration.

## Run

```powershell
python -m unittest discover -s tests -p "test_versioned_evidence.py" -v
python -m multiagent_ai.versioned_evidence --output results/versioned-evidence-v2.json
```

## Interpretation and limitations

This is a deterministic policy-mechanics benchmark, not a live LLM/RAG evaluation. All registry and scope records are synthetic. Ten cases are not a statistical safety guarantee. The one-current-version-per-canonical-source-in-scope assumption is simplified; real documents may have amendments, transitional provisions, product releases, jurisdictions, contract dates and overlapping effective intervals. The fixture answer labels are not human semantic judgments. The benchmark does not establish a research novelty claim.
