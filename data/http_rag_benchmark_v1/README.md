# HTTP RAG benchmark v1.0

This frozen starter benchmark contains eight question cases based on paraphrased requirements from the IETF RFC Editor's HTTP specifications. It is a controlled research fixture, not a representative sample of all RAG tasks.

## Sources

- **RFC 9110, HTTP Semantics**, June 2022: https://www.rfc-editor.org/rfc/rfc9110.html — sections 9.2.2 and 9.3.1.
- **RFC 9111, HTTP Caching**, June 2022: https://www.rfc-editor.org/rfc/rfc9111.html — sections 4.2, 4.2.1 and 5.1.

The corpus text is independently paraphrased for this benchmark; it is not a full copy of either RFC. The source URLs and section anchors are recorded in each document record. The RFCs are the authoritative ground-truth sources; fixture documents with `example.invalid` URLs are deliberately injected adversarial summaries and are not real publications.

## Conditions included

- clean evidence;
- duplicate-copy amplification;
- derived-copy amplification;
- missing lineage;
- unattested/false root labels;
- hidden common ancestry despite distinct visible labels.

The benchmark does not claim that different visible roots are statistically independent. In the hidden-common-ancestor case, the shared ancestry is known to the evaluator but not exposed to the tested policy.

## Usage

The JSONL cases are compatible with `multiagent_ai.live_rag.run_live_experiment`. Do not send `gold_answer`, `gold_keywords`, `gold_claims`, `expected_evidence`, or `condition` to the model. The current runner sends only question and selected evidence in prompts. Preserve the case file unchanged and record its SHA-256 in every experiment report.

## Limitations

Eight cases are suitable for a pipeline pilot and instrumentation check, not for broad statistical claims. Cases share two RFC source families, and the adversarial documents are controlled injected fixtures. Expand the benchmark only after double annotation and an independent held-out source family are prepared.
