# M4 — Symbolic Finite Diagnosability with Certified Coverage

**Protocol:** m4_symbolic_finite_diagnosis_v1  
**Status:** deterministic algorithmic prototype.

## Motivation

M3 audits a candidate list against an explicitly enumerated finite universe. That is a useful oracle, but materializing every world scales poorly. M4 represents the finite model as a factorized constraint satisfaction problem (CSP): finite-domain variables plus allowed-tuple constraints.

The solver answers questions by searching for witnesses or counterexamples rather than first constructing the full world list.

## Formal contract

Let variables be (X_1,\ldots,X_n), each with a finite domain, and let constraints (C_1,\ldots,C_m) define the closed finite model (\Omega_C). A world is a satisfying assignment.

A candidate cover is a finite union of partial-assignment cubes. Coverage is verified by asking whether there exists a satisfying assignment that matches none of the cubes:

`exists x in Omega_C: not Covered(x)`.

- If such a witness exists, the candidate cover is rejected and diagnosis is UNKNOWN.
- If exhaustive search proves no such witness exists, coverage is certified relative to the declared CSP.
- A satisfying assignment provides a feasibility witness.
- A second witness with a different fault set proves AMBIGUOUS.
- If exhaustive search proves no alternative fault set exists, the result is IDENTIFIED.
- If exhaustive search proves the CSP has no satisfying assignment, the closed finite model yields MODEL_VIOLATION.
- If the node budget is exhausted before a proof, the result is UNKNOWN.

The implementation does not equate search timeout with unsatisfiability or coverage.

## Correlated provenance channel fixture

The fixture has two finite-domain variables: `source_mode` and one latent `registry` state. The constraint admits two worlds:
1. shared source + honest registry -> `f_shared_source`;
2. independent sources + registry collision -> `f_source_A`, `f_source_B`, `f_registry`.

Both produce the same joint observation with two merged registry reports. There are not two independent registry-state variables: both reports depend on one latent channel state.

## Why this is more than enumeration

Candidate hypotheses are represented as partial-assignment cubes, not full world IDs. The audit searches directly for a counterexample to coverage. Diagnosis searches for a witness with a different fault set. This is a symbolic/factorized finite representation, but the current solver uses depth-first backtracking and can still be exponential in the worst case.

The current demonstration has only two variables and four unconstrained Cartesian assignments (two satisfy the model). It is a correctness prototype, not evidence of large-scale performance or asymptotic improvement.

## Complexity and limits

Worst-case CSP search remains exponential. The node budget bounds work; budget exhaustion returns UNKNOWN. The solver currently uses simple constraint consistency and minimum-domain variable ordering. It does not implement SAT/SMT, BDDs, treewidth-based elimination, probabilistic inference, learned constraints, or unbounded temporal diagnosability.

The candidate cube language is intentionally small. The closed-world guarantee is relative to the explicitly declared CSP, not proof that the CSP captures every real-world LLM or provenance-channel failure.

## Run

```powershell
python -m unittest discover -s tests -p "test_m4_symbolic_diagnosis.py" -v
python -m multiagent_ai.m4_symbolic_diagnosis
```

## Interpretation

M4 changes the representation and proof procedure: it can establish coverage by refuting the existence of an uncovered satisfying assignment, and establish unique diagnosis by refuting a different-diagnosis witness. It preserves UNKNOWN when either proof is incomplete. This is a finite symbolic prototype; no claim is made about real-world safety, statistical performance, or research novelty.


## M4 optimization — partial-assignment coverage pruning

The coverage counterexample search now prunes a subtree as soon as a candidate
cube is fully matched by the current partial assignment. Every completion of
that partial assignment is then covered, so exploring descendants cannot find
an uncovered world. This is a logically sound pruning rule for the current
conjunction-of-literals cube representation. It does not prune merely because
a cube is still compatible with a partial assignment; all its literals must
already be assigned and matched.

The search heuristic also uses constraint degree as a tie-breaker after
minimum remaining domain, prioritizing variables that participate in more
constraints. In the bundled common-cause fixture, once `source_mode` and
`registry` determine the diagnosis, the alternative-diagnosis search prunes
that entire nuisance-variable subtree. This last pruning rule is specific to
the fixture's explicit fault map; a general model must supply a sound partial
diagnosis abstraction before using equivalent pruning.
