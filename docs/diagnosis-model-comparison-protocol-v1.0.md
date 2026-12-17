# Diagnosis model comparison protocol v1.0

Date: 2026-12-16  
Repository: SzymonZaw/TestD2  
Research frame: **Diagnosability-Aware Safe Reconfiguration of Multi-Robot VLA Teams under Correlated Perception Failures**

## 1. Purpose and conclusion

This document compares the implemented diagnosis families by their actual contracts and defines a fair shared-scenario benchmark. It deliberately does not collapse distinct estimators into one algorithm.

**Current conclusion:** the strongest existing paired quantitative comparison is between marginal probabilistic diagnosis and joint observation/communication diagnosis in vla_team/joint_experiment.py. Both models are built from the same finite hypothesis IDs, priors, detector likelihoods and sampled episodes. The joint model observes message availability; the marginal model integrates it out. This is a controlled comparison of whether informative dropout should be treated as evidence.

The deterministic finite-trace, multichannel-temporal, simulation-evidence and local-fault methods currently use different hypothesis spaces, inputs, horizons or labels. Their reported results cannot be ranked against the joint/marginal Monte Carlo scores as if they were competing models on one dataset. The six-scenario temporal experiment is a design/identifiability test, not a stochastic accuracy benchmark.

## 2. Implemented model families

| Family / implementation | Evidence and model | Missingness | Temporal scope | Appropriate claim |
|---|---|---|---|---|
| Deterministic set-valued: diagnosability.py | Boolean robot observation traces; experimenter-defined allowed traces per hypothesis | No native missing-value likelihood | Fixed finite horizon | Exact compatibility and observational equivalence inside a declared finite model |
| Marginal probabilistic: probabilistic_diagnosis.py | P(o given H), prior and posterior over complete boolean traces | None is marginalized; missingness itself carries no information | Fixed configured horizon | Bayesian ranking under supplied likelihoods/priors and non-informative missingness assumption |
| Joint probabilistic: joint_diagnosis.py | P(o,m given H), including observation and message-availability mask | Availability is explicit evidence | Fixed configured horizon | Bayesian diagnosis when dropout may depend on the latent fault hypothesis |
| Joint/marginal paired experiment: joint_experiment.py | Same finite robot error-vector hypotheses and paired generated episodes | Direct comparison of informative joint mask vs marginalization | One time step | Controlled test of the value of communication-availability evidence in the specified synthetic model |
| Multichannel set-valued: multichannel_diagnosis.py | Action alarms, RGB alarms, independent cue and directed links | None is unavailable/wildcard, not clear | Single step and temporal variant | Compatibility of heterogeneous evidence signatures in a finite hand-authored model |
| Temporal independent-evidence: evidence_diagnosis.py | EvidenceStep windows and persistent corroboration rules | Channel-specific availability | Sliding window | Persistence/corroboration behaviour under the chosen rule; not a learned causal posterior |
| Simulation diagnosis: simulation_diagnosis.py | Simulator-specific observations and ground-truth-separated traces | As defined by simulator adapter | Simulator horizon | Behaviour in the abstract synthetic simulator only |
| Local fault diagnosis: local_fault_diagnosis.py | Camera miss plus idealized geometric proximity cue | Explicitly guarded by cue availability/persistence | Persistent window | Local camera-fault indication in the MuJoCo model; proximity is not a physical sensor |

### Non-interchangeable outputs

- Deterministic compatibility sets and probabilistic credible sets are not the same quantity. A credible set depends on priors, likelihoods and a chosen mass threshold.
- identified in a probabilistic model means a one-element credible set at the configured threshold; it does not mean certainty.
- A temporal corroboration flag is not a posterior probability or a causal root-cause estimate.
- Local camera-fault diagnosis uses a different, structured sensor hypothesis than the robot error-vector model.
- A common-cause label is not inferred merely because several robots alarm together.

## 3. What is already compared on matched episodes

run_joint_experiment(JointExperimentConfig) builds both models in _build_models from the same hypothesis IDs and priors. For each Monte Carlo episode it samples one latent hypothesis and one joint observation/availability signature, constructs one partial observation, and sends that exact partial observation to both diagnose_joint and diagnose_probabilistic.

The report compares, for both diagnosis methods:
- false attributions;
- unknown-truth recall;
- set-valued coverage;
- identified fraction;
- selective risk;
- multiclass Brier score;
- negative log-likelihood;
- top-label expected calibration error.

It also reports simple OR, majority and disagreement binary detection baselines. These are binary team-detection baselines, not causal diagnosis models.

Existing regression evidence in tests/test_vla_team_joint_experiment.py checks:
1. deterministic reproducibility and both model outputs;
2. a setting with fault-dependent dropout where joint diagnosis has lower negative log-likelihood than marginal diagnosis;
3. equal nominal/faulty dropout likelihoods where joint and marginal negative log-likelihoods agree;
4. exhaustive-enumeration and parameter validation.

This is a meaningful matched comparison. However, the likelihood tables and priors are experimenter-specified; the result tests a model assumption, not empirical sensor/network performance.

## 4. Shared scenario suite required for cross-family comparison

The following suite is the common benchmark target. Each episode must have one immutable latent truth record and one online evidence record. Every applicable model receives the same online record; no model may access the latent truth. Scenario seeds and episode IDs must be paired across models.

| Scenario ID | Latent condition | Online challenge | Required diagnostic behaviour |
|---|---|---|---|
| S0 nominal | No fault, hazard absent | Clear observations, links available | Avoid false attribution |
| S1 local-R1 | One local perception failure | Persistent R1-specific miss | Identify R1 only if the evidence model separates it |
| S2 local-R2 | Same as S1 for R2 | Robot-symmetric counterpart | No robot-order bias |
| S3 common-cause | Shared perception failure | Correlated false-clear or false-alarm signature | Preserve ambiguity when observationally equivalent |
| S4 multiple-local | Two local faults | Overlapping or sequential misses | Return a set/unknown rather than force one robot |
| S5 informative-dropout | Communication loss depends on fault | Same sensor values, different delivery mask | Joint model may use mask; marginal model must not |
| S6 non-informative-dropout | Delivery independent of fault | Same sensor values and fault-independent mask | Joint and marginal posterior should agree up to numerical tolerance when the model factorizes accordingly |
| S7 out-of-model | Fault/signature absent from declared hypothesis set | Unseen pattern | Return unknown or expose model misspecification |
| S8 partial-channel | One or more channels unavailable | Explicit None, never converted to false | Missing evidence must not be interpreted as clear |
| S9 temporal-separation | Causes indistinguishable at short horizon | Their traces diverge only after later steps | Ambiguous at prefix, identifiable only after separating evidence arrives |

Use at least two robot counts (2 and 3) and multiple temporal horizons for methods that support sequences. Keep a fixed scenario manifest, model version, configuration, seed list and split assignment. For stochastic estimates, use paired seeds and episode-level or seed-cluster bootstrap intervals. Do not treat individual time steps from one episode as independent samples.

## 5. Common metrics and comparison rules

### Metrics shared by diagnosis families

1. Candidate-set coverage: fraction of episodes where the true in-model hypothesis is retained in the returned candidate set.
2. False singleton attribution: fraction of all episodes where a unique cause is reported and is wrong.
3. Identification rate: fraction of episodes returning a singleton.
4. Ambiguous rate and unknown rate, reported separately.
5. Selective risk: error rate conditional on singleton identification.
6. Out-of-model recall: fraction of S7 episodes returned as unknown (only where the method exposes an unknown state).
7. Candidate-set size: mean and distribution, not just its mean.
8. Latency and compute: wall-clock per episode and model enumeration size, measured under the same runtime conditions.

### Additional metrics for probabilistic models

- Multiclass Brier score and negative log-likelihood on the full hypothesis posterior.
- Calibration error with bin counts and reliability plots.
- Sensitivity to prior shift and credible-mass threshold.
- Posterior support and candidate credible set must both be retained in result files.

### Comparison constraints

- Do not compare posterior scores against deterministic compatibility scores.
- Do not convert a missing value to False for one model while another model receives None.
- Do not give one model extra channels, longer horizons, or a more informative hypothesis vocabulary without marking it as a different information condition.
- Compare local-fault and common-cause attribution only when the hypothesis definitions and ground-truth ontology match.
- Report task-level binary detection separately from root-cause diagnosis.
- Report safety/role-allocation outcomes as a downstream experiment, not as diagnosis accuracy.

## 6. Required data contract for the benchmark

Each paired episode should contain:
- episode_id, scenario_id, seed, robot_ids, step_index, timestamp and model/config versions;
- online per-robot evidence (alarm booleans or unavailable values), channel identity and directed communication availability;
- a separate offline-only ground-truth record with latent fault hypothesis, actual hazard, injected common-cause/dropout flags and any per-robot fault labels;
- a manifest proving that all compared models consumed the same online record IDs and did not receive offline labels.

The existing DiagnosisEvidence contract is the downstream diagnosis-to-role boundary. It is not a replacement for the richer raw benchmark record: reducing each diagnosis to identified/ambiguous/unknown and robot candidates would discard posterior, candidate hypotheses, channel availability and calibration information needed for model comparison.

## 7. Current status and next acceptance gates

| Item | Status | Evidence / remaining work |
|---|---|---|
| Joint vs marginal paired synthetic comparison | DONE (software experiment) | joint_experiment.py, tests/test_vla_team_joint_experiment.py; experimenter-specified distributions |
| Deterministic temporal identifiability scenarios | DONE (design experiment) | multichannel_temporal_experiment.py and its protocol; six hand-authored traces, not a statistical benchmark |
| Shared scenario generator S0-S9 | PARTIAL (v0.1) | `vla_team/shared_diagnosis_benchmark.py`; S0-S6 and S8 are executable; S7 open-set and S9 temporal scenarios are explicitly skipped pending compatible models |
| Paired joint/marginal evaluator on shared episodes | DONE (synthetic software benchmark) | `evaluate_shared_episodes` evaluates both methods on identical observed traces and reports set-valued and posterior metrics; this is not yet a cross-family evaluator |
| Paired confidence intervals and prior sensitivity across models | PARTIAL | Existing experiments include selected intervals/sensitivity; no common cross-family evaluator |
| Empirical likelihood estimation/calibration | BLOCKED | No paired physical multi-robot dataset or validated VLA traces |
| End-to-end diagnosis → safe reconfiguration comparison | NOT STARTED | REC-06 remains open; need frozen downstream policies and same episode seeds |

## 8. Reproduction of the shared benchmark\n\nRun from the repository root:\n\n```bash\npython scripts/run_shared_diagnosis_benchmark.py --episodes 1000 --seed 17 --output reports/shared-diagnosis-benchmark.json\n```\n\nThe report contains S0-S6 and S8, with S7 and S9 listed as `NOT_IMPLEMENTED`. Each generated episode stores online `observed_trace` separately from `truth_hypothesis_id`; the diagnosis functions receive only the observed trace. The evaluator rebuilds both probabilistic models with the same scenario likelihood parameters used by the generator. Scenarios are conditional stress tests with a fixed latent error vector, not prior-predictive estimates.\n\n## 9. Interpretation boundary

This protocol and existing comparisons are synthetic/software-level research evidence. They do not establish that the models are calibrated to real VLA teams, that the independent channel is physically independent, or that a diagnosis is a verified causal explanation. The MuJoCo proximity cue is idealized geometry; the RGB detector is a red-marker baseline; physical paired data and VLA inference traces remain absent.

## 9. Reproduction

The verified API is run_joint_experiment(JointExperimentConfig), exercised by tests/test_vla_team_joint_experiment.py. There is no verified standalone run_joint_experiment.py CLI entrypoint; do not assume one exists.


## 9. Shared-episode decision pipeline v0.1

The repository now includes `vla_team/shared_episode_pipeline.py` and `scripts/run_shared_episode_pipeline.py`. A versioned experiment manifest controls scenario IDs, episode count, seed, credible mass, and robot roster. Each generated episode retains one stable ID while the same partial observation is sent to joint and marginal diagnosis; the joint diagnosis is then converted to the canonical diagnosis-evidence contract and passed to a one-step fail-closed supervisory gate and `DiagnosisReconfigurationPipeline`. Ground truth is stored separately for offline scoring.

This is a first shared-episode integration, not yet a shared multi-step task benchmark. The supervisory gate is a single-step decision, communication links and safety approvals are fixed to available/approved in v0.1, and the previous paired-supervisor task-progress experiment still generates its own evidence traces. Therefore no paired effect estimate between the old supervisor policies and this pipeline is claimed. S7 open-set and S9 temporal scenarios remain unimplemented.


## 10. Shared multi-step decision benchmark v0.1

The repository now provides `run_shared_multistep_pipeline`. For each seed it
generates one abstract team task episode and one noisy two-channel
`SensorEvidenceTrace`. The same evidence trace is replayed through every
uncertainty-supervisor policy, including stop/resume and rollback, while a
sliding-window temporal diagnosis and the canonical role allocator process
the same step observations. Episode-level and step-level SHA-256 values bind
the records to the common evidence stream; ground truth remains offline-only.

Reported supervisor outcomes include unsafe attempts, stop fraction, task
completion, rollback and unknown-hold. Reconfiguration outcomes include
diagnosis status, owner changes, team-hold steps and excluded-robot steps,
alongside a descriptive static-role baseline. The allocator is currently an
analytical overlay and does not change the simulator's action commands.
Communication and safety approvals are fixed positive inputs. Therefore this
is a paired-input integration benchmark, not evidence that reconfiguration
improves task performance or establishes safety. Physical and VLA closed-loop
validation remain out of scope.
