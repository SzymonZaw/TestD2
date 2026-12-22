# M5 — Enumeration vs Symbolic Search: Scaling Microbenchmark

**Protocol:** `m5_enumeration_vs_symbolic_scaling_v1`

## Question

Does factorized CSP search (M4) reduce runtime or memory compared with explicit finite-world enumeration (M3-style) as nuisance variables increase?

## Design

The model has two core variables, `source_mode` and one latent `registry` state, constrained to two admissible pairs:
- shared + honest registry;
- independent + registry collision.

Each additional nuisance variable is binary and unconstrained. With (k) nuisance variables, the raw Cartesian space has (2^{k+2}) assignments and the constrained model has (2^{k+1}) valid worlds.

The enumeration baseline materializes every valid assignment and computes its diagnosis set. The symbolic method represents the model as a CSP and verifies a single empty candidate cube, i.e. proves that no satisfying assignment is omitted. Both should report AMBIGUOUS.

## Measurements

For each size the program records:
- raw Cartesian assignments and valid worlds;
- wall-clock seconds;
- Python `tracemalloc` peak bytes;
- materialized world count for enumeration;
- visited search nodes for M4;
- whether the diagnosis statuses agree.

## Interpretation rules

This benchmark deliberately asks M4 to prove coverage of the entire model. It therefore cannot assume symbolic search will win: the current DFS may visit exponentially many nodes to prove the negative query. A positive result is equivalence of diagnoses and transparent resource measurements, not universal scalability. A negative result is still useful: it identifies where stronger propagation, variable ordering, SAT/SMT, BDDs, or decomposition are needed.

Timing and traced memory are Python/environment dependent. This is a microbenchmark, not a production workload or statistical evaluation. It does not test LLM answer quality, provenance extraction accuracy, or real-world safety.

## Run

```powershell
python -m unittest discover -s tests -p "test_m5_scaling_benchmark.py" -v
python -m multiagent_ai.m5_scaling_benchmark --noise-sizes 4 8 12 16 --output results/m5-scaling.json
```


## M4 optimization follow-up

The current symbolic solver prunes a coverage-search subtree once a candidate
cube is fully satisfied by the partial assignment. The optimized solver is
benchmarked under protocol `m5_enumeration_vs_symbolic_scaling_v2`. This is
a targeted improvement for cube-based coverage, not a general polynomial-time
CSP solver; alternative-diagnosis witness search may still be exponential.
