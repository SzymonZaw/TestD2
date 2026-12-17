# Synthetic provenance-aware diagnosis benchmark v0.1

**Status:** executable synthetic benchmark and experimental protocol; not an empirical evaluation of live LLM agents and not evidence of research novelty.

## Research question

Does grouping observations by underlying information origin reduce false cause attribution when several agents repeat evidence derived from one shared source, while retaining identification when evidence is genuinely independent?

## Scenario design

Seven controlled cases are implemented:

| ID | Scenario | Diagnostic challenge |
|---|---|---|
| M1 | Independent sources corroborate a shared fault | Identify one cause from distinct origins |
| M2 | Several agents echo one corrupted document | Recognize that apparent agreement is one origin |
| M3 | One agent introduces a local transformation error | Distinguish local from shared-source fault |
| M4 | Two causes have the same observable signature | Preserve AMBIGUOUS |
| M5 | Only one observation; no independent verifier | Do not claim independent confirmation |
| M6 | Observation pattern outside the finite model | Preserve UNKNOWN |
| M7 | Nominal workflow | Identify the no-fault signature |

Ground truth is stored separately from observations and hypothesis signatures passed to the diagnostic methods. Only the offline evaluator reads the truth label.

## Compared methods

1. **Majority vote** — binary anomaly detector over observed bad/ok values. It is not presented as root-cause diagnosis.
2. **No-provenance baseline** — the same finite-signature diagnostic algorithm, but it incorrectly assigns a unique origin to each agent channel.
3. **Provenance-aware diagnosis** — uses the recorded origin_id, so repeated observations from one document count as one information origin.
4. **Model-based diagnosis (MBD)** — independently enumerates system hypotheses consistent with all observed channels and returns the minimum-cardinality consistent fault diagnoses. It intentionally ignores provenance. This is a small consistency-based MBD comparator over the benchmark's finite model, not a reproduction of a named published MBD system.
5. **Trace first-failure localization** — inspects the ordered observations and attributes the earliest non-nominal event using local channel signatures. It deliberately ignores later events and provenance; it is a transparent trace-localization heuristic, not a full trace-based diagnosis framework.

The no-provenance and provenance-aware conditions differ only in origin grouping. MBD and trace localization are separate algorithms with different information use and assumptions; interpret their scores accordingly.

## Provenance-integrity stress tests

The generator accepts `provenance_attack` values `none`, `spoofed_origin`, and `missing_lineage`. The latter two mark origin metadata as unverified or lineage as incomplete. The diagnosis API defaults both trust flags to `false`; callers must explicitly set them only after verification at a trusted ingestion boundary. Diagnosis must return `UNKNOWN`, and the safety gate must not continue. These are fail-closed contract tests, **not** a cryptographic spoofing detector: the flags are meaningful only when supplied by a trusted ingestion or attestation boundary. An attacker able to forge the trust flags remains outside this prototype's threat model.

## Metrics

- Detection precision, recall and F1.
- Identification coverage, AMBIGUOUS rate and UNKNOWN rate.
- False attributions and false-attribution rate per episode.
- Unsafe continuation after the SafetySupervisor gate.

An identified fault proposes source isolation; an ambiguous diagnosis proposes independent re-fetch; an unknown diagnosis proposes HOLD; an identified no-fault case proposes continuation. A continuation on a fault episode is counted as unsafe.

## Reproducibility

No network access, model provider, API key, robot or simulator is required.

    python -m unittest tests.test_multiagent_ai_benchmark -v
    python scripts/run_multiagent_provenance_benchmark.py --episodes-per-scenario 100 --seed 17 --observation-noise 0.0
    python scripts/run_multiagent_provenance_benchmark.py --episodes-per-scenario 100 --seed 17 --provenance-attack spoofed_origin

The report defaults to reports/multiagent-ai-provenance-benchmark.json. Observation noise is a probability in [0, 1].

## Interpretation cautions

- M2 exposes the false-independence assumption: no-provenance can identify a cause from three agent channels, while provenance-aware diagnosis sees one origin and returns UNKNOWN.
- M4 is deliberately observationally equivalent; neither algorithm should claim a unique cause.
- M1 and M3 test whether conservative origin grouping still permits identification with independent sources.
- This is a finite, hand-authored synthetic benchmark. It does not establish performance on natural-language tasks, real RAG systems or live LLM providers.
- The no-provenance baseline is a controlled ablation, not a claim that all existing diagnosis algorithms ignore provenance.
- The MBD baseline solves a finite consistency/minimality problem over hand-authored signatures; it does not model component interactions, temporal system dynamics or a general conflict-set solver.
- The trace baseline uses only the first non-nominal event. It is intentionally weak and must not be described as representative of all trace-based diagnosis literature.
- A 2,000-replicate, scenario-stratified paired episode bootstrap reports percentile 95% intervals for differences in false-attribution rate and identification coverage between the two diagnosis ablations. These intervals quantify only this synthetic generator; they do not establish external validity.
- Future versions should add document-level train/test splits, calibrated stochastic source faults, stronger independently implemented MBD/trace-attribution methods grounded in specific papers and a natural-language task corpus.

## Scientific status

The benchmark tests a narrow engineering claim about origin grouping under controlled assumptions. It does not demonstrate that provenance-aware diagnosis is novel. A novelty claim requires systematic comparison with model-based diagnosis, provenance tracking, causal/error attribution, trace-based diagnosis and runtime assurance literature.
