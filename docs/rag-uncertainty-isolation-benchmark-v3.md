# RAG provenance uncertainty benchmark v3

## Purpose

Compare three runtime policies under randomized, structurally varied provenance graphs:
`global_hold`, `source_isolation`, and `dependency_aware_hold`. This is a synthetic policy-logic experiment, not an LLM-quality or production-safety benchmark.

## What changed from v2

- Each case is sampled with randomized graph depth, branching, support count, noise count, and fault placement.
- True dependency edges and policy-visible edges remain separate.
- The output reports unique structural fingerprints and graph-size/depth distributions per regime.
- Paired bootstrap intervals resample paired differences within each fixed regime, preserving the benchmark's regime proportions.
- The benchmark continues to report coverage, safe coverage, unsafe continuation, false abstention, and per-regime results separately.

## Regimes

1. `clean`: trusted supporting evidence with randomized shared ancestry.
2. `irrelevant_uncertainty`: clean support plus unrelated unknown/invalid retrieved nodes.
3. `uncertain_sole_support`: the only supporting item is directly unknown/invalid.
4. `visible_bad_ancestor`: a trusted-looking support has an observed bad ancestor.
5. `missing_provenance_edge`: a true dependency is omitted and the support declares lineage incomplete.
6. `false_completeness_attestation`: a true edge is omitted while the support falsely claims complete lineage.
7. `hidden_common_cause`: apparently distinct trusted supports share a latent cause not represented in the observed graph.
8. `mixed_noise_and_dependency`: visible bad ancestry plus unrelated uncertain noise.

Graph structures are randomized within regimes. The generator is deterministic for a fixed seed.

## Reproduction (PowerShell)

```powershell
python -m unittest discover -s tests -p "test_uncertainty_isolation_benchmark_v3.py" -v
python -m multiagent_ai.uncertainty_isolation_benchmark_v3 --cases-per-regime 500 --seed 20261222 --bootstrap-samples 2000 --output results/rag-uncertainty-isolation-v3.json
```

Inspect the aggregate results:

```powershell
python -c "import json; d=json.load(open('results/rag-uncertainty-isolation-v3.json',encoding='utf-8')); print(json.dumps({'summary':d['summary'],'by_regime':d['by_regime'],'paired_differences':d['paired_differences'],'structural_diversity':d['structural_diversity']},indent=2,ensure_ascii=False))"
```

## Statistical interpretation

The primary comparison is paired by case ID. Bootstrap resampling is stratified within each regime, retaining the fixed regime proportions. These intervals describe sampling variation under this generator only. They are not estimates of production prevalence, real-world confidence, or deployment safety.

The structural-diversity report is a diagnostic, not proof that the generator spans realistic workflow topologies. Review the generated cases and vary the seed and cases-per-regime in sensitivity runs.

## Limitations

- Synthetic generator; no LLM, retriever, external registry, or network calls.
- The oracle sees true edges and latent common causes unavailable to policies.
- A silently omitted edge plus false completeness attestation is observationally indistinguishable without an independent completeness mechanism.
- Distinct source IDs do not prove independence.
- Correctness is generator-labelled, not human-adjudicated.
- Policy superiority, if observed, is limited to these definitions, regimes, and generator settings.
