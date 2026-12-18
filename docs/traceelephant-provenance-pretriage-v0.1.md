# TraceElephant provenance candidate pre-triage v0.1

**Date:** 18 December 2026  
**Status:** single-pass structural triage of the existing 135-row candidate sheet. This is not human annotation, not independent double annotation, and not a validated provenance graph.

## Executive result

The candidate sheet contains **135 rows**: **85 exact invocation/result pairs** and **50 calls without a matching `role=tool` result in the exposed message history**.

Among the exact pairs:
- **45** result payloads contain URL candidates;
- **40** have no URL candidate in the redacted result field;
- the privacy-conscious CSV retains **69 URL strings** across those rows, representing **68 distinct URL strings**;
- **2** rows contain DOI-like candidates (2 distinct DOI strings).

The 50 unmatched rows are **not** interpreted as failed retrievals: the result may be stored in `tool_logs` or another field. The sheet's hashes cannot recover the raw payload.

## Candidate population and selection bias

System counts in this sheet: `{"captain-agent":85,"swe-agent":50}`. Tool-name counts: `{"seek_experts_help":85,"str_replace_editor":39,"bash":11}`.

All matched rows are from the Captain-Agent subset; the unmatched sample is from the SWE-Agent subset. No Magentic-One rows appear in this 135-row sheet. Therefore this candidate sheet is **not representative of all 220 failed traces** and cannot support dataset-wide prevalence estimates.

## Conservative preliminary labels

| Preliminary label | Rows | Meaning |
|---|---:|---|
| `RETURNED_LINK_CANDIDATE_ONLY` | 45 | Exact invocation/result ID match and one or more URL strings in the result. A returned link is not proof of retrieval or use. |
| `MATCHED_RESULT_NO_URL_CANDIDATE` | 40 | Exact invocation/result match, but no URL in the redacted result field. |
| `UNMATCHED_IN_MESSAGE_HISTORY` | 50 | No result message with matching ID in exposed message history. Check `tool_logs` before concluding absence. |

These labels classify only the observable structure of the sheet. They do **not** fill `canonical_source_id`, `source_version_or_snapshot`, `claim_id`, `derived_from_ids`, or `independence_group`. Those remain blank intentionally.

## What this establishes

1. Exact `tool_call_id` matching provides a defensible `invoked_as` → `returned_as` relation for the matched rows.
2. URLs in a matched result are candidate returned references, not verified source roots.
3. No row in this sheet can yet be marked as `retrieved_source` based on the redacted CSV alone.
4. A hash of arguments/results supports integrity comparison only if the original payload is available; it cannot reveal content or establish claim support.
5. The 50 unmatched rows require a second pass over the original step `tool_logs` and raw `input.messages`.

The TraceElephant paper describes step-level `tool_logs` as including tool name, input arguments, outputs and execution status. Therefore the next machine-assisted pass must join message-level calls to those logs by step/tool/arguments where possible, and then expose the actual result payload to human annotators. It must not infer a match from tool name alone. [TraceElephant paper](https://aclanthology.org/2026.acl-long.912/).

## Required next annotation pass

For every candidate:
- recover the original, unredacted invocation and result payload from the trace;
- determine whether each URL is a query, returned link, generated citation, or an actually retrieved document;
- verify canonical document identity and version/snapshot;
- locate exact evidence spans and claims, and record `supports`, `contradicts`, `context_only`, or `mentions`;
- identify shared upstream ancestry; use `UNKNOWN` when it cannot be resolved;
- obtain two independent human annotations and preserve disagreements before adjudication.

The paper's original failure-attribution labels do not provide source-root lineage or claim-to-source support labels. The benchmark's full traces are useful inputs, but they do not automatically supply this missing ground truth. [TraceElephant paper](https://aclanthology.org/2026.acl-long.912/).

## Limits

- No raw prompt/result payloads were available in the candidate CSV; it contains hashes and query-redacted URL strings.
- No external URL was treated as proof of retrieval.
- No canonical source version was verified.
- No claim-to-evidence relation or source-independence group was assigned.
- No human annotator, second annotator, or adjudicator has reviewed these rows.
- No DeFA reproduction or LLM-based semantic attribution was run.
