# Set-valued diagnosis on the team simulator v0.1

**Status:** executable online-to-diagnosis adapter and offline evaluation are implemented. The first experiment exposes an identifiability limit in the current simulator observation model; it does not demonstrate reliable causal separation of local and common failures.

## What is connected

`vla_team/simulation_diagnosis.py` connects the simulator's online observation stream to the existing finite-hypothesis diagnosis engine in `vla_team/diagnosability.py`.

- `build_simulator_hypothesis_model(robot_ids)` creates an explicit one-step observation-signature model.
- `diagnose_online_step(...)` reads only the `RobotObservation.hazard_detected` values from one online step.
- `diagnose_online_trace(trace)` diagnoses every online step without reading `ground_truth_steps`.
- `evaluate_simulation_diagnoses(trace)` is an offline-only evaluation function. It reads fault labels and actual hazard state only after the online diagnoses have been produced.

The diagnosis returns all compatible hypotheses. It never picks a causal explanation from an ambiguous set.

## Hypotheses and identifiability

The model includes:
- `nominal_clear`: all robots report no hazard;
- `common_cause_miss`: all robots miss an active hazard;
- `nominal_hazard_detected`: all robots report a hazard;
- local and multiple local misses;
- local and multiple false alarms;
- `unknown_out_of_model`.

The model deliberately includes alternative explanations with identical sensor signatures.

### Result 1: common-mode miss is not identifiable from an all-clear vector

`(False, False, ..., False)` is compatible with both:
- a genuinely clear scene (`nominal_clear`);
- an active hazard missed by every robot (`common_cause_miss`).

The result is `ambiguous`, not a false claim of common-cause identification.

### Result 2: local miss is not causally identifiable from disagreement alone

A vector with one robot reporting no hazard and the others reporting a hazard is compatible with:
- a local miss on the robot reporting no hazard, assuming a hazard is present;
- false alarms on the robots reporting a hazard, assuming no hazard is present.

The same applies to larger proper subsets. Without an independent hazard cue, another sensing modality, or a validated prior model, disagreement does not establish which side is faulty.

### Result 3: unanimous detection has a singleton signature in this limited model

An all-true vector maps to `nominal_hazard_detected`. This is only a signature-level result under the declared hypothesis set, not proof that the hazard exists in the physical world.

## Evaluation semantics

Offline metrics reuse `evaluate_set_valued_diagnoses`:
- set-valued coverage checks whether the offline truth remains among the candidates;
- identified fraction measures singleton diagnoses;
- selective risk measures errors among singleton diagnoses;
- unknown recall measures detection of out-of-model cases.

Ambiguous diagnoses are not counted as successful causal identifications. They are retained as a legitimate safe outcome when evidence is insufficient.

## Run tests

```bash
python -m unittest discover -s tests -p "test_vla_team_simulation_diagnosis.py" -v
```

## Scientific interpretation and next experiment

This is a useful negative result: the current simulator's per-robot binary hazard flags do not contain enough information to distinguish a common-mode miss from a clear scene. The diagnosis layer correctly exposes this limitation.

To make local/common separation experimentally meaningful without leaking ground truth, the simulator needs at least one independent online evidence source, for example:
1. a task-level hazard cue available to all agents but generated independently of the faulty perception channel;
2. a heterogeneous sensor channel with separately modelled common-cause exposure;
3. a time-persistent hazard with independently evolving sensor streams and explicit temporal evidence;
4. an external safety monitor whose evidence source is independent of the VLA perception stack.

The next version should add such evidence as a first-class online observation, define its failure dependencies explicitly, and then compare marginal alarms, majority vote, disagreement, and set-valued diagnosis on matched episodes. The hazard truth and injected fault labels must remain in the offline stream only.

This module is a research harness, not a validated causal diagnosis system, safety case, or evidence of physical robot safety.
