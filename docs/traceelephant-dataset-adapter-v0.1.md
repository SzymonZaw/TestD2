# TraceElephant dataset adapter v0.1

The adapter reads an **already extracted** TraceElephant data directory. It does not download the archive, invoke external APIs, or execute the original agent systems.

## Source and expected layout

Official project: https://github.com/TraceElephant/TraceElephant  
Dataset: https://huggingface.co/datasets/TraceElephant/TraceElephant  
Paper: Chen et al., ACL 2026, DOI 10.18653/v1/2026.acl-long.912.

The official evaluation code reads annotations from `trace_metadata.json` and the number of steps from `step_records.json`. The adapter uses those same file names and normalizes common field aliases for step ID, agent ID, input context, output and tool logs.

Example expected layout:

```text
extracted-data/
  captain-runs-.../
    task-id/
      trace_metadata.json
      step_records.json
```

## Use

```python
from multiagent_ai.traceelephant import load_traceelephant_directory

cases = load_traceelephant_directory("path/to/extracted-data")
model_input = cases[0]["trace"]
gold_for_offline_evaluator = cases[0]["gold"]
```

The `trace` object deliberately excludes `mistake_agent`, `mistake_step` and `mistake_reason`. These values are returned separately under `gold`. Keep the gold object outside all prompts and model calls.

## Provenance warning

The published TraceElephant trace records contain detailed execution context, but the adapter does not find an explicitly attested source-root provenance DAG in the documented fields. It sets `provenance_available=False` and does not infer root independence from agent identity, message identity or execution order. To evaluate lineage-aware diagnosis on this dataset, provenance must be reconstructed from additional source/tool artifacts and independently validated; otherwise the correct epistemic outcome is UNKNOWN for lineage-dependent claims.


### Tool-log event extraction extension (18 December 2026)

The adapter now exposes `extract_tool_log_events(steps)`, a schema-tolerant extractor for nested records inside each step's `tool_logs`. It inventories candidate tool events and links an invocation to a result only when:
- both records expose the same explicit `tool_call_id`, `call_id` or `invocation_id`;
- one record exposes an argument/input field;
- a different record exposes a result/output/response/content field.

The dataset audit script now includes a `tool_log_event_audit` section with event counts, per-system counts, exact-ID link counts and hashed/redacted examples. It does not expose raw tool payloads in the report. It deliberately does not use step adjacency, matching tool names, URL overlap, or generic `request_id` values to infer a link.

This is a candidate-event extraction layer, not a confirmed interpretation of the dataset's tool-log schema. A link means only that two log records share an explicit identifier and have invocation-like/result-like fields. It does **not** prove successful execution, retrieval of an external document, canonical source identity, source version, claim support, or independence. The extractor may miss events whose schema uses unrecognized field names; the original `tool_logs` payload remains preserved in `raw_record` for manual review.

## License and data governance

The Hugging Face dataset metadata states CC BY 4.0, and the paper's artifact appendix describes the traces and annotations as CC BY 4.0. Attribute the authors and paper when using or adapting the data. The paper also warns that upstream task sources such as GAIA, AssistantBench and SWE-Bench retain their own license/usage terms. Check each upstream dataset's conditions before redistribution or publication.

## Current status

The adapter has been run on the full public archive. The initial structural audit and the subsequent content-level scan are recorded below. The earlier statement that the archive had not yet been downloaded is superseded by these completed runs.

## Completed public-archive audit (18 December 2026)

The repository's GitHub Actions job downloaded and processed the public archive successfully.

- Archive size: **596,610,649 bytes**; SHA-256: `8e5df3e402abfa6666ae1b656a5d516395134163774b5da1a3abae99cb83a582`.
- Extracted JSON files: **440**.
- Loaded annotated traces: **220** (all 220 had both `mistake_agent` and `mistake_step` labels).
- Systems: Captain-Agent **85**, Magentic-One **91**, SWE-Agent **44**.
- Step records: **5,960**; all 5,960 had normalized input context and output content; **2,414** had tool logs.

### Content-level reference scan

A second scan examined strings in input messages, outputs, tool-call arguments and tool logs. It found:

- HTTP(S) URL strings in **175/220 traces**; **128,062 occurrences** and **4,865 distinct host+path targets** after removing query strings for deduplication.
- DOI-like strings in **22/220 traces**; **4,130 occurrences** and **188 distinct normalized DOI strings**.
- Bracketed numeric markers such as `[3]` in **80/220 traces**.
- Text markers such as `Source:` or `References:` in **45/220 traces**.
- URL matches appeared predominantly in input messages (4,396 step-level occurrences/coverage entries), with smaller counts in outputs (323) and tool logs (41). DOI matches appeared in input messages (439), outputs (22) and tool logs (7).

These are heuristic string-match counts, not counts of validated citations. The URL inventory includes repeated conversation context and structured vocabulary/metadata URLs (for example schema.org); the same URL can be copied through many later messages. DOI and bracket markers can likewise be repeated or quoted. The counts must not be interpreted as 128,062 independent retrievals or 4,865 independent sources.

### Explicit tool-call linkage

The follow-up audit found **1,519 distinct tool-call IDs** in the message histories and **85 tool-result messages** with explicit `tool_call_id`. Exact ID matching linked **85 invocation/result pairs** across **85 traces**; **1,434 call IDs** had no matching result message in the exposed trace messages. This is a genuine, machine-checkable invocation-to-result relation for those 85 pairs, but it does not identify the returned source root, prove that the result payload is complete, or establish that two retrieved results are independent. Tool-call arguments and tool logs contain additional candidate URLs, but a URL in an argument is not proof of what the tool actually retrieved.

### What the audit says about provenance

The conservative field-name inventory found only `input.messages.tool_call_id` among the configured lineage-like keys (**85 occurrences**). It did not find explicit `source_id`, `document_id`, `origin_id`, `parent_ids`, or a declared source-root DAG in the normalized schema.

The content scan materially changes the assessment: TraceElephant does contain many source-reference candidates, including URLs, DOI strings and citation-like markers. Therefore, the earlier broad statement that the dataset contains no source references would be incorrect. However, the scan does **not** establish a validated mapping from each claim to the exact retrieved document/version, nor the derivation chain from retrieved content through intermediate agent messages to final claims. Nor does it prove source independence. Repeated URLs may be quoted, copied, searched for, or returned as metadata; distinct URLs may resolve to mirrors or versions of the same underlying source.

**Research consequence:** TraceElephant can support a new, narrower empirical task: reference-candidate extraction and partial tool invocation/result linkage from full traces. It still cannot currently serve as ground truth for source-root independence or formal provenance-aware diagnosability without a manually validated subset and a documented annotation protocol. The next valid step is to sample matched and unmatched tool events, inspect their arguments/results, resolve canonical document identity, and annotate claim-to-source and source-derivation edges with adjudication. Only then can lineage-aware diagnosis be evaluated on that subset.

The run is a dataset content/schema audit only: no DeFA reproduction, LLM attribution calls, agent replays, or counterfactual interventions were performed.

Content scan + annotation-template workflow: https://github.com/SzymonZaw/TestD2/actions/runs/50358915855  
Audit JSON and CSV annotation-template artifact (30-day retention): https://github.com/SzymonZaw/TestD2/actions/runs/50358915855/artifacts/17255296024  
Annotation protocol: [traceelephant-provenance-annotation-protocol-v0.1.md](traceelephant-provenance-annotation-protocol-v0.1.md)  
Earlier structural audit: https://github.com/SzymonZaw/TestD2/actions/runs/50354489780
