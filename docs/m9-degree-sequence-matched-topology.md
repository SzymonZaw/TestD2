# M9 — Degree-Sequence-Matched Topology Benchmark

Protocol: m9_degree_sequence_matched_topology_v1

## Motivation
M8 paired the planted assignment, fault-variable identities, factor count, tightness and diagnosis regime, but the two graph conditions could still have different degree sequences. M9 controls that confound by rewiring the bandwidth-2 graph with connected simple-graph double-edge swaps. Every vertex retains exactly the same degree.

## Paired design
Within each pair, the two graphs share node count, exact degree sequence, edge count (2n-3), planted assignment, seed, fault-variable IDs and fraction, factor tightness, and diagnosis regime. Conditions are the original bandwidth-2 graph and a connected degree-preserving rewiring. The report records accepted swaps and edge overlap so weakly rewired cases remain visible.

Defaults: n in {8,12,16}, 30 families, two tightness values, two fault fractions, and alternating IDENTIFIED/AMBIGUOUS regimes: 360 pairs / 720 graph instances.

## Solver comparisons
Uses M8's four DFS orderings: MRV+degree, min-fill, fixed and seeded random-fixed. Exact enumeration is the diagnosis reference. Node-budget exhaustion remains UNKNOWN.

## Interpretation limits
Degree sequence is controlled, but rewiring also changes clustering, separators, assortativity and other graph properties. Min-fill width is a heuristic, not exact treewidth. A positive result supports sensitivity to graph structure under degree matching, not a general complexity theorem. This is a synthetic binary-CSP benchmark, not an extracted provenance graph or live LLM evaluation.

## PowerShell
```powershell
python -m unittest discover -s tests -p "test_m9_degree_sequence_matched_topology.py" -v

python -m multiagent_ai.m9_degree_sequence_matched_topology `
    --sizes 8 12 16 `
    --families 30 `
    --seed 20261222 `
    --max-nodes 200000 `
    --bootstrap-samples 2000 `
    --output results/m9-degree-sequence-matched-topology.json
```
