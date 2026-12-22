# M12 — Robust Diagnosis across an Uncertain Family of Observation Models

Protocol: `m12_robust_channel_model_family_v1`

## Research question

Can a diagnosis be certified when the exact dependence structure of observation channels is unknown, but a finite family of channel models is available?

M12 operationalizes T3.4 using a shared finite CSP representation and a self-composed ambiguity query.

## Representation: disjoint-union CSP

Each channel model is supplied as a finite CSP with two distinguished variables:
- `diagnosis_var`: the fault-set label;
- `observation_var`: one joint observation signature for the complete query batch.

The compiler creates one shared CSP with:
- a model-selector variable;
- one prefixed copy of each model's variables;
- common `diagnosis` and `observation` output variables;
- guarded factors that force inactive model copies to a reserved OFF value;
- linking factors that copy the selected model's diagnosis and joint signature.

This is an exact disjoint union of finite model spaces. It does not assume that individual query responses are independent. A model should encode the joint response vector as one variable or use explicit joint constraints.

## T3.4 algorithm: self-composition

For an observation y:

1. Restrict the compiled family CSP to `observation = y`.
2. Find one feasible assignment. If exhaustive search proves none exists, return MODEL_VIOLATION.
3. Create two copies of the restricted CSP.
4. Share only the observation variable between the copies.
5. Keep diagnosis variables separate and add an inequality constraint.
6. Search for a satisfying assignment.

Interpretation:
- witness found: AMBIGUOUS, with two concrete model-world witnesses;
- no witness after exhaustive search: IDENTIFIED, with a diagnosis from the feasibility witness;
- budget exhausted: UNKNOWN.

The product construction is a standard self-composition technique. Its use here is an implementation of the robust diagnosis condition, not by itself a novelty claim.

## Soundness conditions

- Every input model must be a closed finite CSP for the claims MODEL_VIOLATION and IDENTIFIED.
- Each model's diagnosis and joint observation variables must correctly encode its semantics.
- The model family must include every model that is considered admissible.
- OFF must not be a value in any source-model domain.
- Search completion must be distinguished from node-budget exhaustion.

Under these conditions, a product witness is a sound ambiguity certificate. Exhaustive exclusion of a product witness is a sound identification certificate relative to the supplied model family.

## Synthetic pilot

The included fixture has two competing explanations:
- shared upstream cause, producing a joint signature in which agents and registry agree;
- independent causes, which can produce the same signature only when a shared registry collision is admitted.

An optional external-check signature is constructed to separate the two explanations. This is a deliberately idealized control, not evidence that a real external service is independent.

## Run locally (PowerShell)

```powershell
python -m unittest discover -s tests -p "test_m12_robust_channel_diagnosis.py" -v

python -m multiagent_ai.m12_robust_channel_diagnosis `
    --families 40 `
    --max-nodes 100000 `
    --output results/m12-robust-channel-diagnosis.json
```

## Limitations and next work

- The pilot uses tiny synthetic finite CSPs and does not measure realistic scaling.
- The external-check channel is discriminating by construction.
- The model family is assumed complete; the tool cannot certify that an omitted real-world channel model does not exist.
- The joint-signature variable is a simple way to avoid false independence. Larger models will need explicit latent-variable and joint-factor representations.
- The disjoint-union encoding introduces inactive variables. It is exact but may be inefficient for many large models.
- The current implementation reuses the M4 finite DFS solver; it is not SAT/SMT, BDD, tree-decomposition or probabilistic inference.
- The pilot tests logical soundness and output statuses, not a doctoral-scale novelty claim.

A substantive next contribution would be a more compact product construction or a structural algorithm whose complexity can be bounded in terms of provenance graph width, number of channel-model families and number of distinct fault diagnoses.
