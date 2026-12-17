# Doctoral Code Completeness Audit and Integration Roadmap v1.0

Date: 2026-12-13
Repository: `SzymonZaw/TestD2`
Thesis frame: **Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**

## 1. Executive assessment

The repository contains a substantial research prototype: episode/manifest abstractions, nominal-calibrated threshold and robust action-anomaly baselines, temporal RGB feature extraction, simulation and evidence-diagnosis modules, paired supervisor experiments, and a SmolVLA fine-tuning/verification path.

It is **not yet a complete end-to-end doctoral implementation**. The principal missing integration is a closed-loop experiment in which actual VLA proposals from multiple agents are monitored, diagnosed under correlated perception failures, passed through an explicit safety gateway, and used to trigger diagnosis-aware role/task reconfiguration in a shared environment.

A successful unit-test suite or synthetic experiment does not establish physical safety, VLA competence, or generalization.

## 2. Latest correlated-channel experiment: verified artifact

GitHub Actions run: [49135196515](https://github.com/SzymonZaw/TestD2/actions/runs/49135196515)

Artifact: `correlated-channel-supervisor-grid`, artifact ID `16685645047`.
Commit: `37852400fc9377eadca0ac1f85812d4c83e32433`.
Schema: `vla-team-correlated-channel-supervisor-grid-0.1`.

The artifact was downloaded and parsed. It contains 16 scenarios, 50 seeds per scenario, five policies, and 2,000 whole-seed bootstrap samples per scenario.

### 2.1 Key observed results

The table gives mean unsafe-attempt rate for `or_stop` and mean task completion for the same policy. Values are fractions.

| Cross-channel common-miss probability | Independent common-dropout probability | OR-stop unsafe-attempt rate | OR-stop task completion |
|---:|---:|---:|---:|
| 0.00 | 0.00 | 0.000 | 1.000 |
| 0.00 | 0.05 | 0.000 | 1.000 |
| 0.00 | 0.20 | 0.000 | 1.000 |
| 0.00 | 0.40 | 0.000 | 1.000 |
| 0.05 | 0.00 | 0.011 | 1.000 |
| 0.05 | 0.05 | 0.011 | 1.000 |
| 0.05 | 0.20 | 0.013 | 1.000 |
| 0.05 | 0.40 | 0.019 | 1.000 |
| 0.20 | 0.00 | 0.050 | 1.000 |
| 0.20 | 0.05 | 0.054 | 1.000 |
| 0.20 | 0.20 | 0.062 | 1.000 |
| 0.20 | 0.40 | 0.081 | 1.000 |
| 0.40 | 0.00 | 0.099 | 1.000 |
| 0.40 | 0.05 | 0.107 | 1.000 |
| 0.40 | 0.20 | 0.117 | 1.000 |
| 0.40 | 0.40 | 0.150 | 1.000 |

For scenarios with a non-zero shared-cause probability, the reported shared-cause signature was ambiguous in 100% of sampled shared-cause steps and identified in 0%. This is consistent with the constructed observation model: when both channels are forced to report clear, the online signature is observationally compatible with nominal clear. It is not evidence that every real-world common-cause fault is unidentifiable; it establishes a limitation for this specific evidence model.

At common-miss probability 0.40 and independent dropout 0.40, mean unsafe-attempt rates were:
- `or_stop`: 0.150
- `unknown_hold`: 0.167
- `hazard_evidence_rollback`: 0.199
- `legacy_fail_closed_rollback`: 0.211
- `bounded_wait_recovery`: 0.097

All five policies reported zero unsafe attempts in the no-common-cause scenarios. With the common-cause channel enabled, unsafe attempts become non-zero. In this experiment, fail-closed treatment of unavailable evidence cannot prevent a false-clear event when both channels provide a valid-looking negative observation.

Important interpretation: `or_stop` has 100% task completion in these scenarios but also incurs non-zero unsafe attempts as shared-cause probability rises. Completion is not a safety metric and must never be presented as one.

## 3. Current implementation inventory

### Implemented research components
- Episode traces, experiment manifests, and online/offline ground-truth separation.
- Nominal-calibrated threshold detector.
- Robust action anomaly scoring and matched team detector evaluation.
- RGB feature extraction and temporal feature-deviation monitor.
- Dataset pipeline for the pinned SO-100 pick-and-place dataset (execution must be verified from an actual artifact before claiming dataset results).
- Abstract multi-robot task simulator with local and common hazard-miss injections.
- Finite-horizon set-valued diagnosability, partial-observation probabilistic diagnosis, joint observation/communication diagnosis, simulator diagnosis, and temporal independent-evidence diagnosis (first-generation research primitives; probability tables are specified by the experimenter rather than learned/calibrated from VLA traces).
- Synthetic two-channel perception experiment.
- Evidence-driven supervisor with hold/stop, bounded rollback, and monitor reassignment variants; first-generation alarm-pattern response/reconfiguration primitive.
- Paired multi-seed supervisor experiments, sensitivity analysis, uncertainty handling, and correlated-channel common-miss experiment.
- Backend-neutral VLA observation/proposal contract, SmolVLA adapter and normalization guards, compact inference trace store, fine-tuning pilot notebook, checkpoint verification script.

### Not yet complete
- Audited inference traces from the fine-tuned SmolVLA checkpoint, including proof that the correct normalization/unnormalization path is applied to the actual loaded policy.
- Multi-agent VLA runtime with synchronized observations, timestamps, robot identities, and explicit action semantics.
- A single integrated perception-to-diagnosis pipeline using actual per-robot observations and proposal streams.
- An integrated diagnosis pipeline that binds the existing set-valued, probabilistic, and joint-diagnosis primitives to actual VLA/perception/communication traces; probability tables are currently specified by the experimenter and are not yet learned and calibrated from empirical VLA data.
- A first fail-closed numeric safety gateway exists in vla_team/safety_gateway.py, is optionally integrated into TeamMonitoringRunner, and now gates the MuJoCo reference-controller target commands before actuator writes. The MuJoCo integration records APPROVE/REJECT/HOLD decisions; rejected/held targets fall back to the current pose. This is a numeric envelope filter, not a formal safety shield, collision checker, invariant proof, or physical safety guarantee. VLA proposals remain proposal-only and are not executed.
- Diagnosis-aware task/role reconfiguration with feasibility checks, conflict resolution, rollback semantics, and recovery conditions.
- Shared closed-loop environment in which executed actions alter subsequent observations and task state.
- End-to-end multi-agent VLA evaluation, realistic correlated-fault families, and a frozen benchmark protocol.
- Physical robot validation, if physical-safety claims are intended. This is not required for a simulation-only research contribution, but then claims must remain simulation-scoped.

## 4. Integration architecture to implement

The target dataflow is:

1. **Observation ingress** — timestamped per-robot RGB/state observations, camera identity, validity, and synchronization metadata.
2. **VLA proposal** — one proposal per robot with checkpoint/model identity, preprocessing identity, action-space schema, and raw plus postprocessed outputs.
3. **Perception/action monitors** — temporal perception score, action anomaly score, communication/heartbeat evidence.
4. **Evidence fusion and diagnosis** — set-valued hypotheses plus calibrated probabilities only where calibration is justified; explicit UNKNOWN and OUT_OF_MODEL states.
5. **Safety gateway** — deterministic constraints over current state and proposed action; outputs APPROVE, REJECT, or HOLD with reason codes. The gateway must not infer safety from a detector score alone.
6. **Team reconfiguration** — task/role allocation conditioned on diagnosis set, uncertainty, robot availability, and feasibility constraints.
7. **Environment/action execution** — only approved actions are applied; next observations are generated from the changed world.
8. **Trace and offline evaluation** — online logs exclude ground truth; labels and injected latent causes are stored separately and joined only for offline evaluation.

Every interface must be versioned and validated. No implicit action dimension, joint order, units, timestamps, robot IDs, camera substitution, or normalization-stat selection is allowed.

## 5. Work packages and acceptance criteria

### WP0 — Evidence and reproducibility freeze
- Archive the correlated-channel JSON artifact and record its digest.
- Add a machine-readable experiment manifest with code commit, dataset/model revisions, seed range, parameters, and artifact hashes.
- Add a result-audit script that validates schema, counts, denominators, and online/ground-truth separation.
- Acceptance: same commit/config/seeds reproduce identical non-bootstrap outputs; bootstrap differences are reproducible under a recorded bootstrap seed.

### WP1 — SmolVLA inference evidence
- Run inference using the fine-tuned checkpoint, not only the base checkpoint or processor-only verification.
- Persist raw checkpoint output, processor output, normalization metadata, input image keys, state/action dimensions, and checkpoint hash.
- Add a fail-closed action-schema and processor audit.
- Acceptance: independent test verifies expected state/action shapes, finite values, correct normalizer keys, and a known synthetic round-trip; no unsupported metric is reported against reference actions until action semantics are established.

### WP2 — Multi-agent VLA runtime contract
- Define versioned ObservationPacket, ActionProposal, RobotHealth, and TeamStep records.
- Enforce monotonic step IDs, timestamp tolerance, exact robot roster, and explicit camera/action schemas.
- Acceptance: deterministic replay with at least two policy adapters and rejection tests for stale, missing, reordered, malformed, or mismatched records.

### WP3 — Diagnosis v1
- Formalize hypotheses for local miss, shared cause, independent-channel dropout, local false positive, cross-channel common miss, and out-of-model events.
- Separate identifiability from posterior confidence. Preserve equivalent candidate sets when signatures cannot distinguish causes.
- Calibrate probability outputs only on held-out calibration episodes; evaluate coverage, selective risk, Brier/log score where applicable, calibration error, false attribution, and OOD recall.
- Acceptance: tests include observationally equivalent hypotheses and ensure no causal label is emitted when evidence cannot identify it.

### WP4 — Safety gateway (first software-filter milestone implemented)
- Implemented: `vla_team/safety_gateway.py`, robot-specific `SafetyLimits`, `SafetyState`, deterministic APPROVE/REJECT/HOLD records, stale/missing-state fail-closed handling, action/state bounds, action-delta limits, and replay prevention.
- Optional integration into `TeamMonitoringRunner` records per-robot gateway decisions. The MuJoCo reference-controller targets now pass through the gateway before the simulator actuator interface; VLA proposals are still not connected to that executor.
- Remaining: derive and validate physical/task-specific limits; add geometry, collision, reachability, barrier-function or other justified safety constraints; verify against the actual environment.
- Support APPROVE, REJECT, HOLD, emergency-stop request, and auditable reason codes.
- Require explicit robot/action mapping and reject missing or stale state.
- Partial simulation acceptance added: MuJoCo tests exercise approved reference-controller targets and verify out-of-envelope targets are rejected and the robot holds its current pose. Remaining: adversarial stale/missing/replay tests at the simulator boundary, geometry/collision constraints, and a separately validated action mapper before any VLA action can reach an executor. No physical executor is connected.

### WP5 — Diagnosis-aware reconfiguration
- Implement task/role allocation with robot capability, availability, communication, and safety constraints.
- Make reconfiguration depend on the diagnosis candidate set and uncertainty; use conservative fallback when causes are not identifiable.
- Add feasibility checks, transition logging, recovery/rollback, and hysteresis to prevent oscillation.
- Acceptance: paired tests show reconfiguration changes assignment, preserves constraints, and does not silently re-enable a robot with unresolved fault status.

### WP6 — Closed-loop multi-agent environment
- Integrate two or more policy adapters, shared task state, action execution, observation generation, communication faults, and correlated perception faults.
- Include both common-cause and partially correlated fault models; avoid assuming the independent channel is independent by construction.
- Acceptance: one command runs a complete episode from reset through VLA proposals, monitoring, diagnosis, safety filtering, reconfiguration, and terminal evaluation.

### WP7 — Final benchmark and thesis evidence
- Freeze train/calibration/test episode splits and benchmark configuration before final evaluation.
- Compare no-monitor, single-robot, OR fusion, majority, disagreement, independent-cue, diagnosis-only, safety-only, and full proposed method baselines.
- Report safety, task performance, diagnosis quality, reconfiguration cost, latency, communication overhead, and uncertainty intervals.
- Run ablations and stress tests across correlation strength, common-cause duration, dropout, delay, false alarms, OOD faults, robot count, and task difficulty.
- Acceptance: reproducible artifact bundle, complete provenance, tests, and claims limited to the tested environment.

## 6. Scientific guardrails

- Synthetic sensor probabilities are experimental controls, not empirically calibrated real sensor properties.
- The independent evidence channel must not be called independent unless conditional dependence has been measured or explicitly modelled.
- A common-cause hypothesis is not identifiable from a signature that is also generated by nominal operation; preserve the ambiguity.
- Zero observed unsafe attempts in a finite synthetic sample does not prove safety.
- Task completion, stopped fraction, and rollback count are not substitutes for safety metrics.
- Ground truth and injected fault labels must never influence online decisions.
- No physical safety claim follows from the current abstract simulator.

## 7. Immediate next implementation sequence

1. Extend the MuJoCo gateway integration with stale/missing/replay adversarial tests and geometry-aware constraints.
2. Obtain and audit a real SmolVLA inference trace from the fine-tuned checkpoint.
3. Implement versioned multi-agent runtime records and deterministic replay.
4. Integrate temporal perception/action monitors and communication evidence into the synchronized runtime.
5. Define and validate a checkpoint-specific VLA action mapper; only then consider routing VLA actions through the gateway.
6. Implement diagnosis-aware role/task reconfiguration with feasibility, rollback, and hysteresis.
7. Close the loop across VLA proposals, monitoring, diagnosis, safety filtering, reconfiguration, and MuJoCo execution; then freeze the benchmark.

The thesis title and fixed doctoral charter remain unchanged. This roadmap is an implementation plan, not a claim that the scientific gap or final method has already been validated.


## Progress update — 2026-12-13

- Correlated-channel experiment rerun and audited in GitHub Actions run [49135779708](https://github.com/SzymonZaw/TestD2/actions/runs/49135779708). The 16-scenario, 50-seed-per-scenario artifact passed schema/grid/seed/policy validation. SHA-256 of the source JSON: `1542ba6a69fedc56dfe971fa350c4f0d9d82694f3e19448c0e756abee1c5d95a`.
- Added result auditor: `scripts/audit_correlated_channel_results.py`, tests: `tests/test_correlated_channel_result_audit.py`.
- Added `vla_team/safety_gateway.py` and `tests/test_vla_team_safety_gateway.py`.
- Integrated optional per-robot safety decisions into `TeamMonitoringRunner`; missing safety state yields HOLD; gateway approvals are still proposal-only and do not execute actions.
- Validation: VLA team research core passed on commit `80127d10a811508d06769870e4ddc61a97bdccb0`; full Python tests passed on the same commit (workflow run [49136414688](https://github.com/SzymonZaw/TestD2/actions/runs/49136414688)); Python checks passed on that code lineage. Documentation-only commits followed.
- Next: connect temporal RGB monitors and communication evidence to the synchronized runner, then implement diagnosis-aware task/role reconfiguration and closed-loop environment execution.


## Progress update — 2026-12-14

- Integrated the existing SafetyGateway into run_mujoco_team_episode as an optional pre-actuation filter for the MuJoCo reference controller. Each robot's target position is represented as an explicitly named numeric proposal; current planar state and simulation timestamp are supplied to the gateway.
- APPROVE sends only the gateway-approved target to MuJoCo. REJECT/HOLD sends the current pose instead. Every decision, reason code, source label, and execution status is stored in the online trace. The backend metadata explicitly records that VLA actions were not executed.
- Added --safety-gateway to scripts/run_mujoco_team_simulator.py; the flag uses explicit per-robot action/state bounds and per-step action-delta limits.
- Added MuJoCo integration tests for (a) approved reference-controller targets reaching the simulator and (b) out-of-envelope targets being rejected with the robot held at its current pose.
- Scope boundary: this is an integration test of the safety gateway with a deterministic reference controller. It does not establish VLA closed-loop execution, collision avoidance guarantees, or physical safety. The SmolVLA adapter continues to produce proposal-only records.
- Validation: GitHub Actions MuJoCo workflow run [49191309555](https://github.com/SzymonZaw/TestD2/actions/runs/49191309555) completed successfully. It compiled the modules, passed the MuJoCo test file (including the new gateway tests), ran the existing headless episode, and ran a second headless episode with --safety-gateway enabled. Repository-wide Python tests [49191309486](https://github.com/SzymonZaw/TestD2/actions/runs/49191309486) and Python checks [49191309541](https://github.com/SzymonZaw/TestD2/actions/runs/49191309541) also completed successfully. These are GitHub Actions results; no claim is made that tests or a MuJoCo episode were run locally or in Colab.


## Progress update — synchronized MuJoCo runtime

- Added directed inter-robot communication fault injection via `MujocoCommunicationFault` and CLI options `--communication-dropout`, `--communication-start`, and `--communication-end`.
- Each synchronized MuJoCo step now records both directed communication edges. Availability is online evidence; the active fault identity/cause remains offline-only ground truth.
- Added a versioned `EpisodeTrace` artifact with observation, detector, proposal, communication, diagnosis, safety-decision, execution, and ground-truth events. Ground-truth events are explicitly marked `ground_truth_only`; the trace exposes online and offline partitions and summary counts.
- Added per-robot execution records for the MuJoCo reference controller and persist the combined trace as `episode_trace.json`.
- VLA adapter outputs, when configured, remain proposal-only. The simulator still executes the deterministic reference controller, optionally filtered by `SafetyGateway`; no VLA action mapping/execution is claimed.
- Added tests for directed communication dropout and online/offline trace separation. CI now runs a communication-fault smoke episode in addition to the prior physics and gateway runs.
- Validation: the MuJoCo GitHub Actions workflow [49191856944](https://github.com/SzymonZaw/TestD2/actions/runs/49191856944) completed successfully on code commit `97427bbb4ee2ac18beced4dc372e550aed469bb3`: all nine MuJoCo tests passed, including trace separation and directed communication dropout; compileall passed; reference episode, safety-gateway episode, and bidirectional communication-dropout episode all completed and wrote trace artifacts. Repository-wide Python tests [49191856913](https://github.com/SzymonZaw/TestD2/actions/runs/49191856913) and Python checks [49191856837](https://github.com/SzymonZaw/TestD2/actions/runs/49191856837) also completed successfully on the same code commit.


## Progress update — diagnosis-aware role allocation (2026-12-14)

- Added `vla_team/team_reconfiguration.py`: a standalone, stateful role allocator with persistent-diagnosis confirmation, recovery hysteresis, explicit communication-feasibility checks, and SafetyGateway approval inputs.
- The allocator changes logical task ownership only. It does not execute actions and is not yet wired into the MuJoCo episode loop; the integration boundary is intentionally explicit rather than claiming end-to-end reconfiguration.
- Conservative behavior: ambiguous/unknown diagnosis never excludes a robot; incomplete directed communication or any missing safety approval produces team hold; recovery requires consecutive explicit clear diagnoses.
- Added six unit tests covering persistent-fault handoff, ambiguity, communication loss, safety veto, recovery hysteresis, and monotonic step validation.
- Python unit-test and compile checks were triggered on GitHub Actions for commit `5f0c355adc306176bd41f022a964c8f53673fa81`; results must be checked before treating this milestone as validated.
- Remaining: map actual diagnosis hypotheses to robot identities, integrate the allocator into the MuJoCo action loop, test task feasibility/capabilities and rollback, and evaluate against non-reconfiguration baselines. This component is a first allocator primitive, not a complete diagnosis-aware team reconfiguration system.


## Progress update — 2026-12-14: MuJoCo role-allocation integration

The diagnosis-aware role allocator is now connected to the MuJoCo actuation loop behind an explicit online-diagnosis input. When enabled, it consumes per-step `diagnosis_status` and `candidate_faulty_robots` records, the simulator's directed communication-availability matrix, and the per-robot SafetyGateway approvals. A persistent unique local-fault diagnosis can hand the single logical task-owner role to the other robot; ambiguous/unknown diagnoses do not create exclusions. Communication loss or a safety veto forces a team hold. Non-owner and excluded robots are commanded to hold, and role/transition/execution records are included in the online trace.

The CLI accepts a JSON file through `--reconfiguration-diagnoses-json` and requires `--safety-gateway`. Example shape:

```json
{
  "0": {"diagnosis_status": "identified", "candidate_faulty_robots": ["robot-1"]},
  "1": {"diagnosis_status": "identified", "candidate_faulty_robots": ["robot-1"]}
}
```

**Important boundary:** the current temporal evidence diagnoser still does not identify a specific faulty robot. The reconfiguration input is therefore explicitly caller-supplied online diagnosis evidence; it is not silently inferred from team-level hypothesis labels and is not read from simulator ground truth. The current controller remains the MuJoCo reference controller, not SmolVLA. This integration exercises the role handoff and actuation hold path, but does not yet close the perception-to-localized-diagnosis loop.

Added MuJoCo integration tests cover persistent identified fault handoff, ambiguity without exclusion, communication-loss team hold, and the requirement for an enabled safety gateway. CI status is pending for the integration commits at the time of this note.


## Progress update — 2026-12-14: automatic local-fault diagnosis connected to reconfiguration

Added `vla_team/local_fault_diagnosis.py` and connected it directly to the MuJoCo episode loop. In automatic mode, each synchronized step records per-robot camera detection and the simulator's independent geometric proximity cue. The local diagnoser requires at least two robots to have positive proximity cues and a persistent, consistent single-camera miss before identifying one robot. Multiple simultaneous misses remain ambiguous (shared cause versus multiple local failures); inadequate cue coverage remains unknown. The online diagnosis is passed directly to `DiagnosisAwareRoleAllocator`, and the resulting owner/standby/excluded roles gate the reference-controller targets through the existing SafetyGateway.

This is deliberately scoped to the simulator: the so-called independent range channel is an idealized geometric proximity proxy computed from MuJoCo state, not a physical sensor and not a learned perception output. It is not ground-truth fault-label access, but it is also not evidence of real-world diagnosability. The controller is still the MuJoCo reference controller; SmolVLA proposals are not executed.

The CLI now supports `--automatic-reconfiguration` and requires `--safety-gateway`. Example headless reproducibility run with a local camera dropout while both robots start within the proxy's corroboration range:

```bash
python scripts/run_mujoco_team_simulator.py --headless --safety-gateway \
  --automatic-reconfiguration --fault local --fault-start 2 --fault-end 25 \
  --steps 30 --output results/automatic-local-diagnosis
```

Added unit tests for persistent single-robot localization, shared-camera ambiguity, inadequate independent-cue coverage, inconsistent/transient misses and non-consecutive evidence windows. Added MuJoCo integration tests for automatic local-fault handoff and non-exclusion under a shared camera fault. CI was triggered for commit `6bc73d731cf95b4cba1392d4d7bf7c4124e791c8`; results were still running when this note was written.


## Progress update — 2026-12-16: physical synchronized perception ingestion

Added `vla_team/synchronized_perception.py` and
`scripts/diagnose_synchronized_perception.py` as a separate physical-data
diagnostic path. It accepts per-robot RGB detector confidence/threshold outputs
together with timestamped independent physical sensor hazard cues. It validates
robot coverage, consecutive step indices, increasing timestamps, camera/range
synchronization (default 50 ms), physical-origin declarations, detector/sensor
identifiers, and RGB frame SHA-256 digests. Frame paths are constrained beneath
a caller-supplied root; missing frames, path traversal and hash mismatches are
rejected. Online records containing ground-truth/fault-label fields are
rejected. Diagnosis requires persistent camera misses against independent
physical sensor confirmation; simultaneous misses remain ambiguous.

This path does not use MuJoCo state and does not execute physical robot
commands. It consumes detector outputs; it does not claim that the current
handcrafted RGB feature extractor is a semantic hazard detector. A physical
origin flag is capture-system provenance, not cryptographic hardware
attestation. The independent physical sensor can itself fail or share a
common cause, so the diagnosis is not causal proof or a safety guarantee.

Added unit tests for physical-origin enforcement, timestamp skew, frame hashes,
path traversal, GT leakage rejection, missing robot channels, local-vs-shared
diagnosis and insufficient independent cues. Protocol and CLI usage are
documented in `docs/physical-synchronized-perception-protocol-v0.1.md`.

**Evidence boundary:** there are still no paired physical RGB recordings,
independent physical sensor logs or two-robot detector outputs in the
repository. The importer is implemented and testable, but no real-hardware
diagnosis experiment has been run and no such result is claimed. The previous
MuJoCo geometric-proxy path remains simulation-only.


## 10. Master checklist kompletności kodu doktorskiego

Szczegółowy rejestr wymagań, statusów DONE/PARTIAL/BLOCKED/NOT STARTED, kryteriów akceptacji, dowodów, zależności i definicji ukończenia znajduje się w dokumencie [Master checklist kompletności kodu doktorskiego v1.0](doctoral-code-completeness-master-checklist-v1.0.md). Statusy checklisty są migawką stanu repozytorium na 2026-12-16 i nie należy utożsamiać testów jednostkowych lub symulacji z walidacją fizyczną.


## 11. RGB detector pipeline implementation update — 2026-12-16

Added the first executable image-to-diagnosis path:
- `vla_team/rgb_perception_pipeline.py`: decodes referenced RGB frames, runs a deterministic red-marker pixel detector, extracts RGB descriptors and per-robot temporal feature deltas, hashes frames, and passes measured detector outputs to the synchronized diagnosis module.
- `scripts/run_rgb_perception_pipeline.py`: JSONL capture CLI with explicit robot roster, frame root, detector threshold/tolerance, timestamp-skew and persistence settings.
- `tests/test_rgb_perception_pipeline.py`: generated-image tests for local persistent miss, shared miss, decode failure, provenance flag and threshold validation.
- `docs/rgb-perception-pipeline-v0.1.md`: input contract, run instructions and evidence boundaries.

**Scope limit:** this is a working RGB pixel-processing baseline, not a semantic object/hazard detector. The red-marker fraction is a heuristic score, not a probability; its threshold still needs task-specific calibration. Temporal RGB feature deltas are recorded but are not yet fused into causal diagnosis. Test fixtures use generated images and synthetic independent-sensor cues. No physical capture, semantic recognition, VLA inference, actuation or physical safety claim is established. The corresponding checklist items PER-03 and PER-04 are therefore PARTIAL, not DONE.


## 12. Spójność architektury i CI — 2026-12-16

Wprowadzono porządkowanie granic odpowiedzialności bez udawania pełnej
integracji end-to-end:

- Dodano `vla_team/alarm_response.py` jako jawnie nazwany moduł coarse
  alarm-pattern response; `TeamMonitoringRunner` importuje go bezpośrednio.
  `vla_team/reconfiguration.py` pozostaje kompatybilnym shimem zachowującym
  dotychczasowe API. `team_reconfiguration.py` jest odrębnym allocator'em ról.
- `vla_team/team_reconfiguration.py` pozostaje kanonicznym allocator'em ról.
  README i `docs/vla-team-architecture-boundaries-v1.0.md` określają, jakie
  dane musi otrzymać i dlaczego team-level alarm nie może sam wskazać
  konkretnego uszkodzonego robota.
- Wyraźnie rozdzielono trzy obecne ścieżki: proposal-only monitoring runner,
  MuJoCo z lokalną diagnozą/allocator'em i kontrolerem referencyjnym oraz
  fizyczny RGB ingestion, który nie jest jeszcze podłączony do runtime.
- Workflow VLA uruchamia się także po zmianach w skryptach, testach i
  zależnościach. Workflow MuJoCo uwzględnia moduły allocator'a, lokalnej
  diagnozy, SafetyGateway, trace i skrypty; wykonuje też osobne testy
  allocator'a i lokalnej diagnozy.
- `pyproject.toml` ma teraz opcjonalne zależności `dev` zgodne z
  `requirements-dev.txt`.

To jest poprawa spójności dokumentacji, granic modułów i automatycznej
walidacji. Nie jest to integracja RGB → lokalna diagnoza → allocator w jednym
runtime, nie dodaje semantycznego detektora człowieka i nie zmienia statusów
walidacji fizycznej/VLA. Po zmianach wymagane jest potwierdzenie CI na nowych
commitach.


## 13. Wspólny kontrakt diagnozy i kontrolowany replay RGB → allocator — 2026-12-16

Dodano `vla-team-diagnosis-evidence-0.1` jako wspólną granicę pomiędzy
źródłową diagnostyką a allocator'em. Kontrakt waliduje status, roster robotów,
indeksy i czas, źródło dowodów oraz okno obserwacji. Adapter przekazuje
allocator'owi wyłącznie status i kandydatów; łączność i zatwierdzenia
bezpieczeństwa pozostają osobnymi wymaganymi wejściami.

Pipeline RGB emituje teraz rekordy kontraktu. Nowy
`run_rgb_reconfiguration_experiment.py` wykonuje kontrolowany replay offline:
dekodowanie klatek → czerwony marker detector → diagnoza z niezależnym cue →
kontrakt → allocator ról. Testy obejmują lokalny persistent miss i handoff,
wspólny miss pozostający niejednoznaczny oraz veto bezpieczeństwa powodujące
team hold.

MuJoCo konwertuje automatyczną diagnozę lokalną do tego samego kontraktu i
przyjmuje rekordy zewnętrzne przez `diagnosis_evidence` /
`--diagnosis-evidence-json`. Stare `reconfiguration_diagnoses` pozostaje
obsługiwane przez jawnie oznaczony adapter kompatybilności.

Granica dowodowa pozostaje niezmieniona: fizyczne pochodzenie i sensory są
deklarowane przez dostawcę danych; MuJoCo używa idealizowanego proxy
geometrycznego. Replay nie jest runtime'em czasu rzeczywistego, nie steruje
robotem i nie stanowi gwarancji bezpieczeństwa. Semantyczny detektor nadal
wymaga anotowanych danych i kalibracji.


## 14. Anotacje RGB i kalibracja progu detektora — 2026-12-16

Dodano generator nieoznaczonego szablonu
`scripts/create_rgb_annotation_template.py`, schemat `vla-team-rgb-annotation-0.1`
i split `vla-team-rgb-episode-split-0.1`. Generator weryfikuje obrazy i
SHA-256, ale nie przypisuje etykiet. Każda klatka ma identyfikator epizodu,
kroku, robota/kamery, referencję i SHA-256 obrazu, dwa niezależne głosy oraz
etykietę końcową. Rozbieżności wymagają niezależnego adjudykatora; etykieta
`uncertain` pozostaje w raporcie jakości, ale nie uczestniczy w binary metrics.

`vla_team/rgb_detector_calibration.py` i
`scripts/calibrate_rgb_detector.py` walidują schemat, integralność obrazów,
pełne przypisanie epizodów do rozłącznych splitów oraz brak identycznych
obrazów pomiędzy splitami. Próg jest wybierany wyłącznie na calibration split
(max F1, tie-break niższy FPR i wyższy próg; opcjonalny limit FPR). Test jest
raportowany z zamrożonym progiem. Raport zawiera macierz pomyłek, precision,
recall, F1, FPR, specificity, accuracy, balanced accuracy i Wilson 95% dla
recall/FPR.

Raport można przekazać do `run_rgb_perception_pipeline.py` przez
`--calibration-report`; detector output zapisuje jego `calibration_id`.
Dokumentacja: `docs/rgb-annotation-and-calibration-protocol-v0.1.md`.

Ograniczenia: nie dodano rzeczywistych klatek ani anotacji. Testy są syntetyczne.
Wynik jest kalibracją progu wąskiego detektora czerwonego markera, a nie
kalibracją prawdopodobieństwa ani walidacją detekcji semantycznych. Fizyczne
pochodzenie w anotacji jest deklaracją producenta danych, nie hardware
attestation. Brak jeszcze latency, OOD i episode-cluster bootstrap.


## 15. Diagnosis model comparison — shared evidence and benchmark protocol (2026-12-16)

Added [Diagnosis model comparison protocol v1.0](diagnosis-model-comparison-protocol-v1.0.md). The audit distinguishes deterministic finite-trace diagnosis, marginal probabilistic diagnosis, joint observation/communication diagnosis, multichannel set-valued diagnosis, temporal corroboration, simulator diagnosis and the MuJoCo local-fault detector by their actual input contracts and assumptions.

The existing joint-vs-marginal experiment is already a paired comparison: both methods use the same finite robot error-vector hypotheses and priors, and each sampled episode is sent to both models as the same partial observation. Regression tests cover the informative-dropout case and the equal-dropout control. This supports a narrow conclusion about whether message availability is informative under the experimenter's specified likelihood tables; it does not validate those tables empirically.

The protocol defines ten shared scenario classes (nominal, each local fault, common cause, multiple local faults, informative and non-informative dropout, out-of-model, partial-channel and temporal-separation), a paired episode/ground-truth split, common set-valued metrics, probabilistic-only proper scoring rules, and constraints against comparing incompatible outputs.

**Implementation update (same date):** added `vla_team/shared_diagnosis_benchmark.py`, CLI `scripts/run_shared_diagnosis_benchmark.py`, and `tests/test_shared_diagnosis_benchmark.py`. The executable v0.1 catalogue contains S0-S9; S0-S6 and S8 generate common episode records and are evaluated by joint and marginal probabilistic diagnosis on exactly the same observed traces. The report retains offline truth separately, includes set-valued and posterior metrics, and records the paired NLL difference. S7 (open-set/out-of-model) and S9 (temporal separation) are explicitly marked `NOT_IMPLEMENTED` because the current likelihood model cannot represent them. This is a shared probabilistic benchmark, not yet a cross-family comparison: deterministic, multichannel, temporal-evidence and local-fault adapters are still missing.\n\n**Status remains PARTIAL.** The new conditional scenario suite is a synthetic stress test, not a prior-predictive population estimate; likelihoods and priors remain experimenter-specified. Physical paired robot data and validated VLA inference traces remain absent. Checklist item DIA-07 records this boundary.


## 16. Shared-episode decision integration (v0.1)

Added `vla_team/shared_episode_pipeline.py`, a CLI entrypoint, a versioned manifest/result contract, and regression tests. Joint and marginal diagnosis receive the same generated observation; canonical evidence from joint diagnosis feeds a one-step fail-closed supervisory gate and the existing logical role allocator. Episode identity is preserved across these stages and ground truth remains separately labelled for offline evaluation.

This closes only a narrow synthetic integration slice. It does not connect the multi-step task-progress supervisor to the same raw episode stream, does not vary communication/safety inputs in the shared generator, does not execute robot actions, and does not provide physical/VLA closed-loop validation. Existing `paired-supervisor` results remain a separate experiment and are not paired with this new benchmark.


## 17. Shared multi-step supervisor integration — 2026-12-17

Added `run_shared_multistep_pipeline` to `vla_team/shared_episode_pipeline.py`,
the CLI `scripts/run_shared_multistep_pipeline.py`, and
`tests/test_shared_multistep_pipeline.py`. Each seed creates one abstract
team-simulation episode and one noisy two-channel `SensorEvidenceTrace`.
All existing uncertainty-supervisor policies consume that same trace, while
the temporal evidence diagnosis and canonical role allocator process its
same per-step observations. The output preserves episode IDs and SHA-256
fingerprints at episode and step level; offline ground truth is separated.

The role allocator currently runs as an analytical overlay: its owner/exclusion
decisions are not wired into the task-progress simulator's action commands.
Communication is fixed to fully available and all safety approvals are true.
Thus the benchmark enables paired observation-level comparison of diagnosis,
supervisor stopping/rollback and allocator decisions, but does not establish
that role reconfiguration improves task completion or physical safety.
