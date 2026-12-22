# M8 — Paired Topology and Variable-Ordering Experiment

**Protocol:** m8_paired_topology_variable_ordering_v1

## Research question

When variable count, factor count, planted assignment, diagnosis-variable identities, factor tightness and diagnosis regime are held fixed within pairs, how does changing graph topology affect exact diagnosis search? Does the answer depend on the DFS variable-ordering strategy?

M8 addresses two confounds in M7: topology-specific seeds changed the planted instance, and fault variables were selected by node degree. M8 pairs the topology conditions and selects fault variables by fixed IDs.

## Paired design

For every pair, both graphs share:
- the same n, seed and planted binary assignment;
- exactly 2n-3 binary factors;
- the same factor-tightness setting (0.5 or 0.75);
- the same fault fraction and fixed fault-variable IDs (x0, x1, ...);
- the same IDENTIFIED/AMBIGUOUS regime.

Only the edge set/topology changes:
- bandwidth2: edges between positions at distance one or two;
- random_fixed_m: a seeded sample of exactly 2n-3 edges.

Default dimensions are n in {8,12,16}, two tightness values, two fault fractions, two diagnosis regimes, and 30 paired families per cell. The regime alternates across the 30 families, so this yields 360 topology pairs / 720 graph instances. The default experiment may take time; CI uses a smaller smoke configuration.

The planted assignment uses a separate deterministic RNG stream from graph generation. Factor tuple augmentation uses another deterministic stream. Fault-variable identity is fixed by index and does not depend on graph degree.

## Search strategies

Each strategy runs the same sound finite-CSP consistency checks and two-query diagnosis procedure (first satisfying world, then a world with a different fault set):
1. mrv_degree: dynamic minimum remaining values, then highest factor degree, then variable name;
2. min_fill: static min-fill elimination order on the primal graph;
3. fixed: lexicographic variable order;
4. random_fixed: one seeded random permutation, fixed for the whole search.

A node-budget exhaustion returns UNKNOWN. It is not treated as an exhaustive diagnosis result. The enumeration baseline independently materializes all assignments and computes the exact diagnosis set.

## Outcomes and analysis

Per graph instance: valid-world count, exact diagnosis count/status, DFS visited nodes, runtime and peak traced memory for enumeration and each search strategy, min-fill induced width, and status agreement.

For each n and search strategy, the report calculates paired random_fixed_m minus bandwidth2 differences in runtime and visited nodes. Bootstrap intervals resample paired family differences, not individual topology rows. Negative time differences mean the random graph was faster. The fraction of pairs where the random graph was faster is also reported.

The min-fill width is an ordering-dependent heuristic statistic, not exact treewidth. A paired topology effect is not automatically a causal effect of treewidth: degree sequence, separators, clustering and other graph properties also change with topology. Comparing search strategies helps test whether an observed topology effect is specific to a particular DFS ordering.

## Interpretation boundaries

- This is a synthetic binary-CSP experiment, not an extracted provenance graph benchmark or a live LLM workflow evaluation.
- The planted generator is controlled and not empirically calibrated.
- Pairing removes the M7 mismatch in planted assignments and diagnosis-variable identities, but it does not make the two graph families identical in every structural property.
- DFS ordering variants are not SAT/SMT, BDD, tree-decomposition or probabilistic inference baselines.
- Bootstrap intervals quantify variability over generated paired families; they are not production confidence guarantees.
- A correlation between min-fill width and DFS cost does not establish a general complexity law.

## Run locally (PowerShell)

Smoke run:

\`\`\`powershell
python -m unittest discover -s tests -p "test_m8_paired_topology_ordering.py" -v

python -m multiagent_ai.m8_paired_topology_ordering \`
    --sizes 8 12 \`
    --families 2 \`
    --seed 20261222 \`
    --max-nodes 200000 \`
    --bootstrap-samples 100 \`
    --output results/m8-smoke.json
\`\`\`

Full default run:

\`\`\`powershell
python -m multiagent_ai.m8_paired_topology_ordering \`
    --sizes 8 12 16 \`
    --families 30 \`
    --seed 20261222 \`
    --max-nodes 200000 \`
    --bootstrap-samples 1000 \`
    --output results/m8-paired-topology-ordering.json
\`\`\`
