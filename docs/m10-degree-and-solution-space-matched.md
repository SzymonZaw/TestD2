# M10 — Degree- and Solution-Space-Matched Topology

Protocol: `m10_degree_and_solution_space_matched_v1`

M9 controls the exact degree sequence, planted assignment, fault-variable identities and factor count. However, rewiring can still change the number of satisfying worlds and distinct diagnoses. M10 adds rejection matching: a rewired graph is retained only if exact enumeration gives the same number of valid worlds and distinct diagnoses as its bandwidth-2 partner.

## Controls
- same n, edge count, exact degree sequence, planted assignment, fault-variable IDs, tightness, fault fraction and regime;
- deterministic endpoint-keyed factor tuple choice, avoiding dependence on the iteration order of the edge list;
- exact matching on valid-world count and diagnosis count;
- same four M8 DFS variable-order strategies;
- report all candidate pairs, accepted pairs, match rate and unmatched reasons/counts.

## Important selection limitation
This is a conditional matched-sample experiment. Rewired graphs that do not match the reference solution-space cardinalities are excluded. The match rate must be reported; a low match rate indicates that the estimand applies only to a selected subset of rewirings. Equal counts do not imply equal diagnosis identities or equal distribution of solutions.

## Interpretation
A persistent cost difference in accepted pairs is stronger evidence of sensitivity to graph arrangement beyond degree sequence and solution-space cardinality. It is not a causal proof about treewidth: rewiring also changes clustering, separators and assortativity. Min-fill width remains a heuristic, not exact treewidth. The benchmark is synthetic and does not establish performance on LLM provenance graphs.

## PowerShell
```powershell
python -m unittest discover -s tests -p "test_m10_solution_space_matched_topology.py" -v

python -m multiagent_ai.m10_solution_space_matched_topology `
    --sizes 6 8 --families 2 --max-rewire-candidates 500 `
    --seed 20261222 --max-nodes 200000 --bootstrap-samples 100 `
    --output results/m10-smoke.json

# Full run after reviewing match rate and runtime
python -m multiagent_ai.m10_solution_space_matched_topology `
    --sizes 8 12 16 --families 30 --max-rewire-candidates 500 `
    --seed 20261222 --max-nodes 200000 --bootstrap-samples 2000 `
    --output results/m10-degree-and-solution-space-matched.json
```
