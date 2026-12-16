# Architecture boundaries: monitoring, diagnosis, safety and role allocation

Status: canonical architecture note for the active VLA doctoral code path.
Applies to: `main`.

## 1. Purpose

This note removes ambiguity between two existing response mechanisms. The repository has a proposal-only monitoring runner and a MuJoCo role allocator. They are related, but they are not interchangeable and must not be described as one already-complete end-to-end controller.

## 2. Canonical responsibilities

| Layer | Canonical module | Responsibility | Does not do |
|---|---|---|---|
| VLA proposal monitoring | `vla_team/team_runner.py` | Collects synchronized per-robot proposals, scores action/perception anomalies, records evidence and produces a monitored response. | Does not allocate task ownership or execute actions. |
| Coarse alarm-pattern response | `vla_team/alarm_response.py` (legacy shim: `reconfiguration.py`) | Maps a boolean alarm pattern to a conservative response request: continue monitored, local verify, team stop, or independent verification. | Does not identify a causal fault or reassign robot roles. |
| Canonical diagnosis-to-role decision path | `vla_team/diagnosis_evidence.py` (`DiagnosisReconfigurationPipeline`) | Validates versioned diagnosis evidence and passes it with complete communication/safety maps to the role allocator. Used by RGB replay and MuJoCo. | Does not infer diagnosis, authenticate sensor provenance or execute actions. |\n| Stateful role allocation | `vla_team/team_reconfiguration.py` (`DiagnosisAwareRoleAllocator`) | The single stateful allocator: hysteresis, exclusion/recovery and communication/safety feasibility. | Does not infer diagnosis or execute actions itself. |
| Simulation-specific local diagnosis | `vla_team/local_fault_diagnosis.py` | Uses MuJoCo camera detections and an idealized geometric corroboration cue to classify a persistent local miss or ambiguity. | Is not a physical sensor diagnoser or a semantic detector. |
| Simulation integration | `vla_team/mujoco_team_simulator.py` | Connects the simulation diagnosis/explicit diagnosis input, role allocator and SafetyGateway to the MuJoCo reference-controller target/hold path. | Does not execute SmolVLA proposals. |
| Numeric proposal filter | `vla_team/safety_gateway.py` | Applies configured numeric bounds, freshness and related fail-closed checks to mapped proposals. | Is not a formally verified collision checker or physical safety guarantee. |
| RGB capture ingestion and offline replay | `vla_team/rgb_perception_pipeline.py`, `synchronized_perception.py`, `diagnosis_evidence.py`, `rgb_reconfiguration_experiment.py` | Decodes RGB captures, runs the red-marker baseline, diagnoses camera misses, emits versioned evidence, and can replay it through the logical role allocator with explicit communication/safety inputs. | Does not detect people/semantic hazards or operate as a live physical controller. |

## 3. Meaning of the two similarly named response modules

`alarm_response.py` is the canonical module for coarse alarm-pattern responses. `reconfiguration.py` is retained only as a backward-compatible import shim. Despite its historical filename, it is not the role allocator.

`team_reconfiguration.py` is the canonical role allocator. New role/task assignment work must use this module or a future versioned interface built around its explicit `ReconfigurationDecision` contract.

Do not silently replace the coarse response in `TeamMonitoringRunner` with role allocation: the runner currently has a team-level alarm pattern, not a validated robot-specific causal diagnosis. Mapping a team alarm index to a faulty robot would be an unsupported inference.

## 4. Current integration boundaries

There are currently two distinct executable paths:

1. Proposal-only monitoring path:
   observations -> VLA proposals -> action/perception anomaly scores -> coarse alarm diagnosis/response -> optional numeric SafetyGateway decision records -> EpisodeTrace.
   This path does not execute actions or perform role allocation.

2. MuJoCo simulation path:
   simulated RGB/camera and geometric proxy evidence (or explicit caller-supplied diagnosis) -> local diagnosis/role allocator -> SafetyGateway -> deterministic reference-controller target or hold -> online trace.
   This path exercises role handoff in simulation, but does not execute SmolVLA proposals.

The physical-format synchronized RGB path now has a controlled offline replay adapter: RGB detector → diagnosis → versioned evidence contract → logical role allocator. Communication and safety inputs must be explicitly supplied per step. This is not a live robot runtime; the physical RGB source is still not connected to a physical controller.

## 5. Rules for future integration

- Diagnosis must carry an explicit robot identity/candidate set, status, evidence source and time/step provenance before it can affect role allocation.
- Team-level alarm-pattern labels must not be converted into robot-specific fault identities without a validated inference rule.
- Ambiguous/unknown diagnosis, incomplete communication, missing safety approval or invalid/stale evidence must not create a new robot exclusion.
- The physical capture path, synthetic experiments and MuJoCo geometric-proxy path must remain separately labelled in results.
- Every change to MuJoCo allocator dependencies must trigger the MuJoCo workflow.
- CI success establishes only the tested software behavior, not physical safety, semantic detector quality or scientific validity.

## 6. Canonical next integration milestone

The versioned `DiagnosisReconfigurationPipeline` is now the shared evidence-to-role-decision entry point for RGB offline replay and MuJoCo. `DiagnosisAwareRoleAllocator` remains the sole stateful role allocator. Recovery streaks advance only when communication is complete and every robot has safety approval. The next milestone is validating this contract on annotated, independently collected data and evaluating a task-specific semantic detector. Do not connect the red-marker detector to a human-safety claim.
