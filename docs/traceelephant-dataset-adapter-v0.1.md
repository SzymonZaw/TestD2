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

## License and data governance

The Hugging Face dataset metadata states CC BY 4.0, and the paper's artifact appendix describes the traces and annotations as CC BY 4.0. Attribute the authors and paper when using or adapting the data. The paper also warns that upstream task sources such as GAIA, AssistantBench and SWE-Bench retain their own license/usage terms. Check each upstream dataset's conditions before redistribution or publication.

## Current status

The adapter and synthetic fixture tests are committed. The 597 MB archive has not been downloaded or processed in this repository; no external TraceElephant results are claimed.

## Completed public-archive audit (18 December 2026)

The repository's GitHub Actions job downloaded and processed the public archive successfully.

- Archive size: **596,610,649 bytes**; SHA-256: `8e5df3e402abfa6666ae1b656a5d516395134163774b5da1a3abae99cb83a582`.
- Extracted JSON files: **440**.
- Loaded annotated traces: **220** (all 220 had both `mistake_agent` and `mistake_step` labels).
- Systems: Captain-Agent **85**, Magentic-One **91**, SWE-Agent **44**.
- Step records: **5,960**; all 5,960 had normalized input context and output content; **2,414** had tool logs.

### What the audit says about provenance

The conservative field-name inventory found only `input.messages.tool_call_id` among the configured lineage-like keys (**85 occurrences**). It did not find explicit `source_id`, `document_id`, `origin_id`, `parent_ids`, or a declared source-root DAG in the normalized schema.

This does **not** prove that no source references are embedded in free text or tool outputs. It does mean the published trace schema, as loaded here, does not directly provide an attested source-root lineage suitable for a formal evidence-independence test. A tool-call identifier is not itself a source-root identifier, and agent/message ancestry is not accepted as a substitute.

**Research consequence:** TraceElephant is now an empirical external dataset for full-trace failure attribution and adapter validation. It cannot, without additional validated extraction/annotation, serve as ground truth for source-root independence or provenance-aware diagnosability. Do not report lineage-aware diagnosis accuracy on these 220 traces as though source-root lineage were available.

The run is a dataset/schema audit only: no DeFA reproduction, LLM attribution calls, agent replays, or counterfactual interventions were performed.

Audit workflow: https://github.com/SzymonZaw/TestD2/actions/runs/50354489780  
Downloadable JSON report (30-day artifact): https://github.com/SzymonZaw/TestD2/actions/runs/50354489780/artifacts/17253161020
