# M6 — Structural Complexity of Uncertain Provenance Graphs

**Protocol:** `m6_structural_provenance_graph_complexity_v1`

## Research question

How do provenance-DAG structure, branching, shared latent channels, and incomplete or false recorded relations affect the relative cost of explicit world enumeration and symbolic diagnosis?

M6 replaces M5's unconstrained nuisance variables with graph-structured uncertainty. The diagnosis is computed from graph reachability and latent fault variables. It does not call M4's fixture-specific `_faults()` function and does not use its fixture-specific nuisance-variable pruning.

## Model

Each generated family contains:
- source/root nodes, intermediate document or transformation nodes, and evidence nodes;
- candidate provenance edges, each with a hidden true-state variable;
- a fixed observation flag for each candidate edge: an observed edge whose true state is absent is a potentially false reported relation; an unobserved edge whose true state is present is a missing provenance relation;
- root-fault variables;
- shared registry-channel variables. Multiple edge-state variables are constrained by one latent channel state, so repeated reports are correlated rather than independent.

The graph is a DAG by construction. Each deterministic seed selects one of two observation regimes: an **identified** regime fixes a single active source fault and a witnessed source-to-evidence path while leaving other edge uncertainty in place; an **ambiguous** regime leaves source-fault and registry-channel states uncertain. Diagnosis contains source faults that can reach an evidence node in the active graph, and relevant corrupted shared-channel faults. The benchmark therefore tests both singleton-diagnosis proofs and alternative-diagnosis witnesses.

## Compared methods

1. **Explicit enumeration:** iterate over the full Cartesian assignment space, reject assignments that violate channel constraints, compute every valid world's diagnosis, and determine whether the diagnosis set is empty, singleton, or non-singleton.
2. **Generic symbolic diagnosis:** use the same finite CSP, find one satisfying world, then ask whether any satisfying world has a different diagnosis. Exhaustive exclusion yields IDENTIFIED; a second diagnosis witness yields AMBIGUOUS; search-budget exhaustion yields UNKNOWN.

Both methods operate on the same exact finite model. Status agreement is a correctness cross-check, not evidence that the model captures real-world failure frequencies.

## Structural measurements

For every graph family, record:
- node, edge, root, intermediate and evidence counts;
- number of observed and unobserved candidate edges;
- number of shared correlation groups and correlated edges;
- maximum indegree and topological frontier width;
- CSP variable count and raw Cartesian assignment count;
- valid-world count, diagnosis count, search nodes;
- wall time and Python `tracemalloc` peak.

Frontier width is reported as a descriptive graph statistic. It is not treewidth and is not used as a formal complexity guarantee.

## Interpretation and limitations

A symbolic speedup is meaningful only if it persists across varied graph families and structural regimes, with diagnosis agreement and completion reported. A symbolic timeout must remain UNKNOWN; it must never be counted as IDENTIFIED.

The generator is synthetic. Edge-state probabilities, registry coupling and fault variables are controlled abstractions, not empirically calibrated distributions. There are no LLM calls, no human provenance annotations, and no real-world safety claims. The current symbolic engine is generic DFS with partial constraint checks, not a dedicated SAT/SMT, BDD, tree-decomposition or probabilistic solver.

## Run locally

```powershell
python -m unittest discover -s tests -p "test_m6_structural_provenance_benchmark.py" -v

python -m multiagent_ai.m6_structural_provenance_benchmark `
    --widths 1 2 3 4 `
    --families 2 `
    --seed 20261222 `
    --max-nodes 200000 `
    --output results/m6-structural-provenance.json
```
