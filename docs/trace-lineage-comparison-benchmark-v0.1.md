# Controlled trace/lineage benchmark v0.1

**Status:** deterministic mechanism test; not an empirical LLM benchmark and not a reproduction of DeFA or TraceElephant.

## Run

```bash
python -m multiagent_ai.trace_comparison
python -m unittest discover -s tests -p "test_multiagent_ai.py"
```

The module prints a JSON report. It performs zero LLM calls and has seven hand-authored cases:
1. two agents echo one source root;
2. corroboration from two distinct verified roots;
3. two distinct source documents pass through one shared transform;
4. incomplete lineage;
5. observationally equivalent causes;
6. an observation outside the finite fault model;
7. an untrusted source root.

## Compared methods

- `output_only_no_lineage`: finite-signature diagnosis where each agent channel is treated as a distinct origin. It represents the no-lineage ablation; it does not mean the actual TraceElephant benchmark only stores outputs.
- `full_trace_dependency_proxy`: deterministic backward graph traversal to the earliest synthetic contract violation. It tests a graph operator, not DeFA's LLM-based semantic edge extraction, candidate recall, segmentation or adjudication.
- `full_trace_lineage_aware`: the same finite signature diagnosis constrained by attested source-root disjointness and fail-closed lineage checks.

All methods receive paired versions of the same synthetic episode. Ground-truth labels are stored in evaluator records and are not passed to the methods.

## Expected mechanism checks

- Shared-root echo: no-lineage can identify a unique signature; lineage-aware diagnosis returns UNKNOWN because the two agent observations share one root.
- Distinct roots: lineage-aware diagnosis can identify a unique signature when both root paths are complete and attested.
- Shared transform: distinct upstream documents do not count as independent evidence when both evidence paths include the same transformation node and therefore share the same root set.
- Incomplete or untrusted lineage: lineage-aware diagnosis returns UNKNOWN.
- Observationally equivalent causes: lineage-aware diagnosis remains AMBIGUOUS.
- Out-of-model observation: diagnosis returns UNKNOWN.

These are design-level expected behaviours, not claims about the superiority of the method on real-world traces.

## Metrics

The report includes status accuracy, identification coverage, false-attribution rate per episode and unsupported-identification rate. With only seven fixed fixtures, confidence intervals and significance tests would be misleading. A larger randomized generator and external dataset evaluation are required for inferential claims.

## Relation to the published methods

TraceElephant is the external full-trace dataset and annotation benchmark. Its 220 failed traces and full input/output/tool records are not bundled in this repository. The adapter in `multiagent_ai.traceelephant` loads an extracted dataset directory containing `trace_metadata.json` and `step_records.json`, and separates gold labels from model-visible trace data.

DeFA is a full LLM pipeline for protocol/semantic dependency recovery, candidate recall, failure propagation and counterfactual adjudication. The proxy in this module is explicitly not a faithful DeFA implementation. The published DeFA numbers must not be compared numerically with this seven-fixture synthetic benchmark.

## Limitations

- Hand-authored scenarios; no sampling from real-world distributions.
- Synthetic contract-violation annotations make the graph proxy stronger than a raw trace localizer without a monitor.
- No LLM judge, semantic edge inference, counterfactual replay, segmentation, external data, or model API calls.
- Source-root disjointness is not statistical independence; unrecorded shared models, prompts, retrievers, indexes and vendors remain possible.
- The trust attributes are test fixtures, not cryptographic attestations.
