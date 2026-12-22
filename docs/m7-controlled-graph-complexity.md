# M7 — Controlled Graph-Structure and Diagnosis-Complexity Experiment

**Protocol:** `m7_controlled_factor_graph_complexity_v1`

## Research question

At fixed variable and factor counts, how does graph topology—and its induced-width proxy—affect exact diagnosis cost? How do factor tightness and the fraction of diagnosis-relevant variables interact with topology?

M6 varied graph size and structure together. M7 controls variable count and factor count, then compares a low-width band graph with a seeded random graph having exactly the same number of variables and factors.

## Factorial design

Default dimensions:
- variables: (n in \{8,12,16\});
- topologies: bandwidth-2 graph and random graph with fixed edge count;
- factors: exactly (2n-3) in both topology conditions;
- factor tightness: 0.5 or 0.75 (2 or 3 allowed binary tuples per factor);
- diagnosis-variable fraction: 0.25 or 0.5;
- regimes: IDENTIFIED and AMBIGUOUS, alternated across independent families;
- default 2 independently seeded families per factorial cell.

The band graph has edges between positions at distance one or two. The random graph samples the same number of distinct edges from the complete graph. The generator plants a satisfying assignment. Every factor admits the planted pair and its bitwise complement; the 0.75 condition admits one additional tuple. In IDENTIFIED cases, diagnosis-variable domains are fixed to the planted values. In AMBIGUOUS cases, those variables remain binary, and the global complement is a second feasible diagnosis witness.

## Structural statistic

The reported `min_fill_width` is the induced width produced by a deterministic min-fill elimination heuristic on the primal graph. It is not exact treewidth and must not be described as such. M7 records it to test whether a structural proxy correlates with runtime under controlled node/edge counts.

## Methods

1. **Enumeration:** enumerate all domain assignments, test every factor, and collect the exact diagnosis set.
2. **Symbolic DFS:** find one satisfying assignment, then search for a satisfying assignment with a different diagnosis. Exhaustive exclusion gives IDENTIFIED; a second witness gives AMBIGUOUS; node-budget exhaustion gives UNKNOWN.

Both methods use the same CSP and diagnosis function. UNKNOWN is never counted as a proof.

## Measurements

Per instance: variable count, factor count, topology, factor tightness, diagnosis-variable fraction, min-fill induced width, Cartesian assignment count, valid worlds, diagnosis count, visited DFS nodes, runtime, peak traced memory, status agreement and symbolic completion.

Group summaries compare the two topology conditions at each fixed (n). Interpret timing medians descriptively; do not infer causal dependence on width from a small number of graph families.

## Limitations

This is a controlled binary CSP abstraction, not a benchmark of extracted document provenance or live LLM agents. The planted constraint generator is not empirically calibrated. Min-fill width is an ordering-dependent upper bound, not exact treewidth. The symbolic solver is generic DFS, not a tree-decomposition algorithm; therefore M7 can reveal correlations and failure modes but cannot establish a theoretical complexity bound. More independent graph families and external solver baselines are needed for strong claims.

## Run locally

```powershell
python -m unittest discover -s tests -p "test_m7_controlled_graph_complexity.py" -v

python -m multiagent_ai.m7_controlled_graph_complexity `
    --sizes 8 12 16 `
    --families 2 `
    --seed 20261222 `
    --max-nodes 200000 `
    --output results/m7-controlled-graph-complexity.json
```
