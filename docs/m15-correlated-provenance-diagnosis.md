# M15 — Correlated Information Failures and Uncertain Provenance

Protocol: `m15_correlated_provenance_diagnosis_v1`

## Research question

When can a multi-agent workflow distinguish a shared upstream information fault
from independent source faults when (a) provenance edges may be missing or
invented, (b) document-version status may be falsely attested, and (c) repeated
reports may share a hidden channel state?

M15 is the first semantic pilot after M14's graph-structure benchmark. It tests
whether uncertainty about the *meaning and reliability* of provenance changes
the set of compatible fault diagnoses.

## Finite model

A hidden world contains:
- source-cause mode: `shared` or `independent`;
- true lineage state: `present` or `missing`;
- true document version: `current` or `stale`.

The diagnosis is a canonical fault-set string derived from these three latent
variables. Each observation-channel model specifies:
- report behavior: honest reports or a shared collision that maps both causes
  to the same report pair;
- edge behavior: exact, omission, or false-present;
- version behavior: exact or false-current attestation.

The complete admissible family contains all 2 x 3 x 2 x 2 = 24 channel combinations.
A joint observation is one indivisible signature. The implementation does not
factor it into independent reports. A separate certificate may be either unavailable
or trusted; a trusted certificate identifies the exact channel-mode triple. This is
an explicit idealized independent-verifier assumption, not a claim that such a
certificate is always available in deployed workflows.

## Compared methods

1. **Full robust family:** all 24 channel models; M12 pairwise symbolic
   diagnosis searches for compatible worlds with different diagnoses.
2. **Independence assumption:** only honest-report models.
3. **Exact-provenance assumption:** only exact-edge and exact-version models.
4. **Combined naive assumption:** only the honest + exact-edge + exact-version
   model.

The last three are intentionally restricted closed-world baselines. Their
unique diagnosis is not a certified conclusion about the complete model family.

The planted latent world supplies an oracle diagnosis for scoring. A false
identification occurs when a method returns IDENTIFIED with a diagnosis
different from the planted diagnosis. AMBIGUOUS and UNKNOWN are not counted as
false unique diagnoses.

## Factors and cases

The benchmark crosses:
- two planted cause modes;
- two true lineage states;
- two true version states;
- two actual report modes;
- three actual edge modes;
- two actual version-attestation modes;\n- two actual certificate modes (trusted or unavailable).

This yields 192 cases per family. Family-specific opaque tokens vary
the observation encoding; they do not represent independent semantic graph
topologies.

## Metrics

Per method: IDENTIFIED / AMBIGUOUS / MODEL_VIOLATION / UNKNOWN rates, false
identification rate over all cases and among identified cases, median search
nodes, and median runtime.

## Run locally (PowerShell)

```powershell
python -m unittest discover -s tests -p "test_m15_correlated_provenance_diagnosis.py" -v

python -m multiagent_ai.m15_correlated_provenance_diagnosis `
    --families 20 `
    --max-nodes 100000 `
    --output results/m15-correlated-provenance.json

python -c "import json; d=json.load(open('results/m15-correlated-provenance.json', encoding='utf-8')); print(json.dumps({'cases':d['cases'],'summaries':d['summaries']}, indent=2))"
```

## Interpretation and limitations

- The full-family result is only as complete as the 24 declared channel
  combinations. A missing real channel model is not detected by M12 itself.
- Restricted baselines illustrate false confidence under closed-world
  assumptions; they are not competing certified methods.
- The oracle has access to planted hidden state; diagnostic policies do not.
- Opaque token variation is not semantic diversity. The next protocol should
  use graph families with different ancestry structures and independently
  annotated trace-derived observations.
- This is a synthetic falsification/diagnostic pilot, not a safety guarantee,
  production evaluation, novelty proof, or evidence of real-world calibration.
- No confidence intervals are reported yet. For inferential claims, add
  family-cluster bootstrap after introducing genuinely diverse independent
  graph families.
