# M3 — Finite Audit of Provenance Hypothesis-Coverage Certificates

**Protocol:** m3_finite_coverage_certificate_audit_v1  
**Status:** deterministic finite-model experiment.

## Research question

Can an independent finite oracle falsify a proposed hypothesis-coverage certificate when the candidate generator omits a compatible world caused by a hidden, correlated provenance-channel failure?

M3 tests the logical contract from Formal Model v0.4. It does not infer a complete real-world fault model from traces.

## Exact reference and candidate sets

Let Omega_ref be the explicitly enumerated finite reference universe and Obs its observation function. For observation o, the checker computes:

H_ref(o) = { w in Omega_ref : Obs(w) = o }.

A candidate generator supplies C(o). The checker reports:
- omitted worlds: H_ref(o) \ C(o);
- candidate worlds compatible with o;
- spurious/incompatible candidates;
- whether the coverage claim is true;
- candidate and reference diagnosis statuses;
- whether claimed feasibility witnesses are genuine.

The certificate is accepted only if no exact compatible world is omitted. A finite list returned by a search procedure is not a certificate by itself.

## Hidden common-cause fixture

The finite fixture contains a world with a genuine shared source and a second world with independent true sources but a latent registry-identity collision. In the second world, both repeated registry responses contain the same fabricated merged lineage. The responses are generated under one latent channel state and form one joint observation, not independent confirmations.

Both worlds produce the same joint observation and have different fault sets. The exact reference diagnosis is AMBIGUOUS.

The false-certificate test supplies only the shared-source world while claiming coverage. The oracle detects the omitted registry-collision world and rejects the certificate. The candidate procedure must return UNKNOWN; the reference model says AMBIGUOUS.

## Exhaustive finite property check

The module enumerates candidate subsets for a tiny finite universe and checks singleton-identification soundness whenever the candidate set covers the exact compatible set and contains a feasible witness. This is exhaustive only for that tiny universe. It is an implementation regression test, not a proof for arbitrary models.

## Implementation and commands

Module: multiagent_ai/m3_certificate_audit.py  
Tests: tests/test_m3_certificate_audit.py

Run:

    python -m unittest discover -s tests -p "test_m3_certificate_audit.py" -v
    python -m multiagent_ai.m3_certificate_audit

Expected unit tests: 8. The demo reports a rejected false coverage claim, a complete joint model with witnessed ambiguity, and successful exhaustive singleton-soundness checks.

## Interpretation and limitations

M3 demonstrates that, in a declared finite universe, an independent exact enumerator can catch an omitted compatible world and reject a false coverage claim. It also demonstrates why repeated outputs from a shared faulty registry cannot be counted as independent evidence.

It does not establish that the finite universe contains all real-world channel failures, that arbitrary natural-language provenance can be converted into a sound finite model, or that a learned generator can produce coverage certificates at scale. There are no LLM calls, probability estimates, or production safety guarantees.

The strongest result is a verified implementation property relative to the reference universe. The central open problem remains constructing a sound, sufficiently precise reference abstraction for realistic LLM workflows.
