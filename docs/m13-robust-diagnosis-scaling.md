# M13 — Robust Diagnosis: Self-Composition vs Explicit Pair Enumeration

Protocol: `m13_robust_diagnosis_self_composition_vs_pair_enumeration_v1`

## Objective

Measure how the M12 self-composition method behaves as:
- the number of admissible channel models increases;
- each model's factorized hidden-state representation grows;
- diagnosis mappings are consistent or heterogeneous across models.

Compare it with an explicit reference that enumerates all compatible model-worlds and checks pairs sharing the same observation for different diagnoses.

## Generator

Each channel model contains two binary equality chains:
`a0 -> a1 -> ... -> aH` and `b0 -> b1 -> ... -> bH`.

Every adjacent pair is constrained to be equal. The joint observation is the pair `a0b0`; the diagnosis is a four-valued label derived from the terminal pair `aH,bH` and a model-specific cyclic mapping.

The equality chains ensure that every hidden variable participates in constraints, while the number of compatible worlds for a fixed observation remains controlled. This deliberately separates factorized model size from the number of compatible worlds.

Two regimes are generated:
- consistent diagnosis maps: every channel model assigns the same diagnosis to a given joint observation;
- heterogeneous diagnosis maps: different models can assign different diagnoses to the same observation.

For observation `00`, the expected result is IDENTIFIED in the first regime and AMBIGUOUS in the second (for at least two models).

## Compared methods

### M12 self-composition
- compile all models into one disjoint-union CSP;
- restrict the joint observation;
- find one feasible assignment;
- search a two-copy product CSP for equal observations and unequal diagnoses.

### Explicit pair enumeration
- enumerate every compatible assignment in every channel model;
- group worlds by joint observation;
- explicitly compare pairs and stop when a pair with different diagnoses is found.

Both methods use exact finite constraints. The enumeration reference uses partial-factor pruning but materializes compatible worlds.

## Metrics

- status agreement and expected-status agreement;
- visited search nodes;
- number of enumerated worlds and pairs checked;
- runtime;
- peak traced Python memory;
- UNKNOWN counts and completion.

Runtime and memory are exploratory measurements. Use repeated independent graph/model families before making performance claims.

## Run locally (PowerShell)

```powershell
python -m unittest discover -s tests -p "test_m13_robust_diagnosis_scaling.py" -v

python -m multiagent_ai.m13_robust_diagnosis_scaling `
    --model-counts 2 4 8 16 `
    --hidden-lengths 2 4 8 `
    --families 2 `
    --max-nodes 100000 `
    --enumeration-max-nodes 500000 `
    --output results/m13-robust-diagnosis-scaling.json
```

For a larger stress run, increase the model counts to 32, chain lengths to 12 or 16, and families to at least 20. Do this only after the smoke tests pass.

## Interpretation constraints

M13 is not a comparison against state-of-the-art SAT/SMT, BDD, tree-decomposition, or probabilistic solvers. Both methods are finite-search implementations in Python. The generator is synthetic and intentionally controlled. The experiment tests the cost of the current representation and the value of finding a counterexample without materializing every compatible world.

The model family is assumed closed. A certificate is relative to the models supplied to the compiler; it does not prove that the real system has no omitted channel model.

## Research value

A useful outcome would be a characterization of when self-composition finds ambiguity witnesses substantially earlier than explicit enumeration, and when proving IDENTIFIED becomes expensive. A stronger contribution would require:
- larger and more varied factor graphs;
- exact treewidth or separator-based analysis;
- multiple independently generated families per cell;
- confidence intervals at family level;
- comparison with a mature SAT/SMT or BDD baseline;
- theoretical bounds in terms of graph width, model count and diagnosis alphabet size.
