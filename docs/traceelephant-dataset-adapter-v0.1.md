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
