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
4. **Legacy finite-signature comparator** (`model_based`) — enumerates consistent hand-authored signatures. Retained for compatibility, but it is not the literature-grounded MBD comparator.
5. **Reiter-style MBD** (`reiter_mbd`) — computes minimal hitting sets of conflict sets supplied by an explicit finite system model. A conflict set states that at least one member component must be abnormal; diagnoses are minimal sets intersecting every conflict. M1–M7 include hand-authored model conflicts; M6 deliberately refers to an unmodeled component and must return UNKNOWN. This implements the central conflict/hitting-set characterization of Reiter (1987), but does not implement a general logical model compiler or de Kleer–Williams GDE's incremental conflict generation and measurement selection.
6. **Pinpoint-inspired request correlation** (`pinpoint_correlation`) — constructs request-level traces with observable success/failure labels and participating components, then ranks components by the difference between failure rates when present and absent. It uses request tagging and failure/success correlation inspired by Chen et al. (DSN 2002). It is a transparent association baseline, not a reproduction of Pinpoint's original data-mining engine.
7. **Trace first-failure localization** — retained as a deliberately weak local heuristic that uses only the first non-nominal event.

The no-provenance and provenance-aware conditions differ only in origin grouping. Reiter-style MBD consumes model-derived conflict sets; Pinpoint-inspired localization consumes a batch of request traces and success/failure labels. They are structurally distinct comparators and their scores should not be interpreted as a head-to-head replication of published systems.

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
- The legacy `model_based` comparator remains a finite-signature matcher. Only `reiter_mbd` implements the minimal hitting-set formulation; its conflict sets are manually specified for this synthetic benchmark, not automatically derived by a general system model.
- `pinpoint_correlation` is inspired by the request tagging and success/failure correlation in Pinpoint, but uses a simple difference in conditional failure rates. It does not reproduce Pinpoint's original data-mining algorithm, platform instrumentation or evaluation setup.
- `trace_first_failure` is intentionally weak and is not representative of the full trace-based diagnosis literature.
- A 2,000-replicate, scenario-stratified paired episode bootstrap reports percentile 95% intervals for differences in false-attribution rate and identification coverage between the two diagnosis ablations. These intervals quantify only this synthetic generator; they do not establish external validity.
- Future versions should add document-level train/test splits, calibrated stochastic source faults, a full GDE-style model/conflict generation pipeline, a more faithful Pinpoint replication or event-graph baseline, and a natural-language task corpus.

## Scientific status

The benchmark tests a narrow engineering claim about origin grouping under controlled assumptions. It does not demonstrate that provenance-aware diagnosis is novel. A novelty claim requires systematic comparison with model-based diagnosis, provenance tracking, causal/error attribution, trace-based diagnosis and runtime assurance literature.


## Literature anchors and implementation mapping

- Reiter, R. (1987), *A Theory of Diagnosis from First Principles*, Artificial Intelligence 32(1), 57–95. DOI: [10.1016/0004-3702(87)90062-2](https://doi.org/10.1016/0004-3702(87)90062-2). The key theoretical result used here is that diagnoses are minimal hitting sets of conflict sets.
- de Kleer, J. & Williams, B. C. (1987), *Diagnosing Multiple Faults*, Artificial Intelligence 32(1), 97–130. DOI: [10.1016/0004-3702(87)90063-4](https://doi.org/10.1016/0004-3702(87)90063-4). GDE diagnoses multiple faults and incrementally uses conflicts and measurement selection. The present baseline does not reproduce all of GDE.
- Chen, M. Y., Kiciman, E., Fratkin, E., Fox, A. & Brewer, E. (2002), *Pinpoint: Problem Determination in Large, Dynamic, Internet Services*, DSN 2002, 595–604. DOI: [10.1109/DSN.2002.1029005](https://doi.org/10.1109/DSN.2002.1029005). Pinpoint tags client requests and correlates failed/successful requests to identify suspect components. The current implementation is a simple request/component association baseline, not a faithful reimplementation.
- Barham, P. et al. (2003), *Magpie: Online Modelling and Performance-aware Systems*, HotOS IX. [USENIX paper](https://www.usenix.org/conference/hotos-ix/magpie-online-modelling-and-performance-aware-systems). Magpie correlates detailed traces across machines and builds probabilistic request-behavior models; it is relevant background but is not implemented as a baseline here.
- Wang, H. et al. (2021), *Groot: An Event-graph-based Approach for Root Cause Analysis in Industrial Settings*, ASE 2021, 419–429. DOI: [10.1109/ASE51524.2021.9678708](https://doi.org/10.1109/ASE51524.2021.9678708). Groot uses event graphs and domain rules for production root-cause analysis; it is a stronger future trace/event-graph comparator, not reproduced here.
- *Graph-based root cause analysis for service-oriented and microservice architectures* (2020), Journal of Systems and Software 159, 110432. DOI: [10.1016/j.jss.2019.110432](https://doi.org/10.1016/j.jss.2019.2067). Graph-based comparison of architecture-state representations is another relevant trace/RCA family.

These anchors establish what the implemented baselines borrow from the literature and, equally importantly, what they do not implement. No claim is made that the benchmark reproduces Pinpoint, GDE, Magpie or Groot.
