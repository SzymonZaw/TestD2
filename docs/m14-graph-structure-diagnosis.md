# M14 — Paired Graph Topology and Diagnosis-Proof Cost

Protocol: m14_paired_graph_topology_and_diagnosis_proof_v1

## Purpose

M13 showed an asymmetry: finding a different-diagnosis witness can be cheap, while proving no such pair exists can require exhaustive search. M14 tests how this changes with factor-graph topology, graph size, and the number of admissible channel models.

This is an exploratory synthetic benchmark, not evidence of general solver complexity or thesis novelty.

## Design

Each channel model has two binary layers, a and b. Each layer has the same connected factor graph; every edge imposes equality. The observed joint signature is (a0,b0); diagnosis is a four-valued label derived from the terminal pair and a model-specific offset.

Regimes:
- identified: all channel models use the same diagnosis mapping;
- ambiguous: model offsets differ, so for at least two models a shared observation can have different diagnoses.

Topologies: path, cycle, ladder, grid, random-connected. Node count is fixed within a topology/size cell; edge counts and min-fill widths are recorded. Random-connected graphs start from a path and add seeded edges.

The experiment distinguishes finding an AMBIGUOUS witness from exhaustively excluding every such pair to prove IDENTIFIED.

## Compared methods

- M12 pairwise symbolic self-composition, with one global node budget.
- M13 explicit compatible-world enumeration and pair comparison.

Both use the same finite CSP model family and observation. The explicit method materializes compatible assignments; the symbolic method searches for a counterexample pair.

## Metrics

Per case: status agreement, expected status, visited nodes, enumerated worlds and pair checks, runtime, peak traced memory, topology, edge count and min-fill width.

Per group: medians, status agreement, UNKNOWN counts and structural descriptors. Multiple rows from one family are not independent statistical samples. This version reports descriptive summaries, not confidence intervals.

## PowerShell commands

Unit tests:
    python -m unittest discover -s tests -p "test_m14_graph_structure_diagnosis.py" -v

Smoke run:
    python -m multiagent_ai.m14_graph_structure_diagnosis --model-counts 2 4 --node-counts 4 6 --topologies path cycle ladder grid random_connected --families 2 --max-nodes 100000 --enumeration-max-nodes 100000 --output results/m14-smoke.json

Larger run:
    python -m multiagent_ai.m14_graph_structure_diagnosis --model-counts 2 4 8 --node-counts 6 8 12 --topologies path cycle ladder grid random_connected --families 20 --max-nodes 100000 --enumeration-max-nodes 500000 --output results/m14-graph-structure.json

## Interpretation cautions

1. Equality constraints and controlled diagnosis offsets simplify the model. This isolates proof cost but does not model all provenance corruption mechanisms.
2. Min-fill width is recorded, not assumed to predict this DFS implementation's runtime.
3. Runtime and memory depend on machine and Python version. Compare paired cases and report family-level uncertainty before making claims.
4. IDENTIFIED is relative to the supplied closed model family.
5. No SAT/SMT, BDD, tree-decomposition, or probabilistic inference baseline is included.
6. Low UNKNOWN counts on a small synthetic run are not a scalability guarantee.

## Research interpretation

A defensible result would be a conditional characterization: for these model families, which topologies and diagnosis regimes make ambiguity witnesses easy or uniqueness proofs expensive? A thesis-level claim additionally needs richer factor relations, realistic uncertain-provenance traces, external solver baselines, and formal complexity analysis.
