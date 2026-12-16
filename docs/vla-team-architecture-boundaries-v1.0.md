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
| Diagnosis-aware role allocation | `vla_team/team_reconfiguration.py` | Stateful allocator with identified/ambiguous/unknown diagnosis, hysteresis, communication and safety feasibility checks. | Does not infer diagnosis and does not execute actions itself. |
| Simulation-specific local diagnosis | `vla_team/local_fault_diagnosis.py` | Uses MuJoCo camera detections and an idealized geometric corroboration cue to classify a persistent local miss or ambiguity. | Is not a physical sensor diagnoser or a semantic detector. |
| Simulation integration | `vla_team/mujoco_team_simulator.py` | Connects the simulation diagnosis/explicit diagnosis input, role allocator and SafetyGateway to the MuJoCo reference-controller target/hold path. | Does not execute SmolVLA proposals. |
| Numeric proposal filter | `vla_team/safety_gateway.py` | Applies configured numeric bounds, freshness and related fail-closed checks to mapped proposals. | Is not a formally verified collision checker or physical safety guarantee. |
| RGB capture ingestion | `vla_team/rgb_perception_pipeline.py`, `synchronized_perception.py` | Decodes and validates RGB captures, runs the red-marker baseline, and diagnoses camera misses against supplied independent-cue records. | Does not detect people/semantic hazards and does not feed the MuJoCo allocator automatically. |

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

The physical synchronized RGB ingestion path is a third, offline diagnostic input path. It validates capture records and detector outputs, but is not yet connected to either runtime path.

## 5. Rules for future integration

- Diagnosis must carry an explicit robot identity/candidate set, status, evidence source and time/step provenance before it can affect role allocation.
- Team-level alarm-pattern labels must not be converted into robot-specific fault identities without a validated inference rule.
- Ambiguous/unknown diagnosis, incomplete communication, missing safety approval or invalid/stale evidence must not create a new robot exclusion.
- The physical capture path, synthetic experiments and MuJoCo geometric-proxy path must remain separately labelled in results.
- Every change to MuJoCo allocator dependencies must trigger the MuJoCo workflow.
- CI success establishes only the tested software behavior, not physical safety, semantic detector quality or scientific validity.

## 6. Canonical next integration milestone

Define and test a versioned diagnosis-evidence record shared by physical capture and simulation adapters. Then add an explicit adapter from that record to `DiagnosisAwareRoleAllocator`. Keep source-specific evidence generation separate. Do not connect the red-marker detector to a human-safety claim; first select and calibrate a task-specific semantic detector on annotated data.
