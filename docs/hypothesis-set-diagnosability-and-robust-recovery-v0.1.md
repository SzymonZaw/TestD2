# Hypothesis-set diagnosability and robust recovery v0.1

**Status:** finite executable formalization / research prototype. It is not a general proof of completeness, a calibrated probabilistic safety case, or a novelty claim.

## 1. Object of reasoning

Let a finite model contain candidate worlds:

[
mathcal W = {w_1,ldots,w_m}.
]

A world is a tuple

[
w=(F,s,o,	au,R,L,A),
]

where (F) is the fault set, (s) the current workflow state, (o) the observable trace, (	au) the trust flag, (R) the visible source-root identifiers, (L) a latent common-cause hypothesis, and (A) the actions safe in that world under the modeled invariant.

The model also carries a completeness assertion (C). This is an explicit assumption supplied by the model builder, not inferred from seeing no counterexample.

For a trusted observation (o^*), the compatible-world set is

[
mathcal W(o^*)={winmathcal W:	au(w)=1 land O(w)=o^*}.
]

An untrusted observation or empty compatible set is not silently repaired by majority voting; it yields UNKNOWN.

## 2. Three-valued diagnosis

Let the possible fault sets be

[
mathcal F(o^*)={F(w):winmathcal W(o^*)}.
]

For a trusted observation with at least one compatible world:

- IDENTIFIED iff (C=1) and (|mathcal F(o^*)|=1).
- AMBIGUOUS iff (C=1) and (|mathcal F(o^*)|>1).
- UNKNOWN iff the observation is untrusted, no world matches, or (C=0).

IDENTIFIED is relative to the declared hypothesis set. It is not an unrestricted causal claim. An omitted fault mode invalidates the completeness assumption and therefore invalidates an identification guarantee.

The output also preserves compatible world IDs, possible fault sets, and possible dependency classes. This prevents a single label from hiding unresolved alternatives.

## 3. Dependence is a latent hypothesis, not a source-ID heuristic

Two worlds may have exactly the same visible source-root IDs and trace, while differing in whether the errors share a latent common cause. Therefore:

[
R_i cap R_j = arnothing
quad
otRightarrowquad
X_i perp X_j.
]

Distinct source IDs alone do not certify statistical independence. A latent common-cause hypothesis remains compatible unless independent evidence or explicit model assumptions exclude it.

Conversely, shared ancestry is useful evidence of a shared information path, but it does not by itself quantify error correlation. The prototype deliberately reports dependency classes as hypotheses, not estimated probabilities.

## 4. Robust action rule

Let (A(w)) be the actions proven safe in world (w). The robust action set is

[
A_{mathrm{rob}}(o^*)=
igcap_{winmathcal W(o^*)} A(w).
]

When the model is complete and the observation is trusted:
- a non-empty intersection yields CERTIFIED with the actions in the intersection;
- an empty intersection yields NO_COMMON_SAFE_ACTION.

When completeness is not asserted, the implementation returns UNKNOWN and exposes no certified action, even if a non-empty intersection exists among the listed worlds.

**HOLD is not a primitive safety axiom.** It is an action like any other and must belong to every compatible world's safe-action set before it can be certified.

The guarantee is conditional: if the actual world belongs to the modeled compatible set, and the per-world action sets correctly encode the safety invariant, every returned robust action is safe in the actual world. It does not cover omitted worlds or an incorrect safety model.

## 5. Executable prototype

- `multiagent_ai/hypothesis_set_safety.py`: world model, compatibility filtering, diagnosis, robust action intersection, and exhaustive finite validator.
- `tests/test_hypothesis_set_safety.py`: checks hidden common causes despite disjoint visible roots, IDENTIFIED vs AMBIGUOUS, incomplete model UNKNOWN, untrusted observations, and action intersection.
- The example deliberately has three indistinguishable worlds with distinct fault hypotheses and no common safe action. The correct result is AMBIGUOUS plus NO_COMMON_SAFE_ACTION, not a guessed culprit or automatic HOLD.

Run:

```bash
python -m unittest discover -s tests -p 'test_hypothesis_set_safety.py' -v
python -m multiagent_ai.hypothesis_set_safety
```

## 6. What this does not prove

1. The finite world set is complete for a real LLM/RAG workflow.
2. The world-specific safe-action sets are correct for a deployed system.
3. A provenance graph identifies all common causes.
4. The method is computationally tractable for large or continuous state spaces.
5. The construction is novel relative to model-based diagnosis, DES diagnosability, runtime assurance, and agentic trace attribution.

## 7. Research propositions to investigate

**P1 — Relative soundness.** Under trusted observations and a complete finite hypothesis set, IDENTIFIED implies every compatible modeled world has the same fault set.

**P2 — Robust-action safety.** If the actual world is among the compatible worlds and each (A(w)) is sound, every action in (A_{mathrm{rob}}) is safe in the actual world.

**P3 — No-common-continuation condition.** If (A_{mathrm{rob}}=arnothing), no action in the modeled action universe is safe in every compatible world.

These follow directly from the definitions and are not presented as new theorems. A substantive theoretical contribution would need nontrivial conditions, e.g. bounded diagnosability, minimal observation refinement, complexity bounds, active information-gathering actions, or probabilistic guarantees under explicitly justified dependence assumptions.

## 8. Next empirical falsification

The next benchmark should generate hidden worlds with:
- shared and partially overlapping source ancestry;
- latent common causes despite distinct roots;
- incomplete or stale provenance;
- multiple simultaneous faults;
- source-version drift and noisy transformations;
- actions whose safety differs across compatible worlds.

Compare the hypothesis-set policy with majority voting, source-root collapse, DeFA-style trace attribution, and a stop/continue baseline. Report diagnosis coverage, false identification, UNKNOWN/AMBIGUOUS rates, unsafe-action rate, task completion, and risk at matched coverage. The ground-truth latent structure must remain inaccessible to the policy.

No real RAG trace or human provenance annotation has yet been evaluated by this prototype.
