# Deterministic multi-robot team simulator v0.1

**Status:** implemented as a discrete-time research harness; not a physics engine and not a closed-loop VLA simulator.

## Purpose

`vla_team.team_simulator` provides the first executable multi-agent substrate for testing independent robot observations, peer communication, and controlled local/common perception faults. It extends the existing synthetic diagnosis and communication models; it does not replace them.

## Model

- Two or more robots have distinct IDs, progress state, observations, actions, and peer-message caches.
- All robots operate on a shared discrete-time task with a finite progress goal.
- A hazard is active on explicitly configured time steps. A robot advances only if neither its current observation nor its latest delivered peer reports indicate a hazard.
- A detected hazard causes a hold action. An advance during an active hazard is recorded as an unsafe attempt and does not increase progress.
- The task succeeds when every robot reaches the configured progress goal.
- This is an abstract coordination task, not robot kinematics, manipulation, collision geometry, or physical safety evidence.

## Controlled perception faults

`FaultInjection` supports:

| Kind | Scope | Effect |
|---|---|---|
| `LOCAL_HAZARD_MISS` | One named robot | The robot reports no hazard during an active hazard step |
| `COMMON_HAZARD_MISS` | All robots | Every robot misses the active hazard in that step |
| `LOCAL_FALSE_HAZARD` | One named robot | The robot reports a hazard when none is active |

Each injection has a step and `cause_id`. These labels are written only to the separate offline ground-truth stream. Online observations and agent actions do not contain cause IDs or ground-truth labels.

## Communication model

Each robot broadcasts its current hazard report and progress to every other robot. `NetworkConfig` deterministically supports:
- fixed step latency;
- dropping every Nth directed message;
- duplicating every Nth directed message;
- reverse ordering for messages delivered on the same step.

A zero configured latency still means delivery on the next discrete step, because messages are sent after the current step's action decision. Message IDs and schedules are deterministic.

This v0.1 network is a deterministic test harness, not a realistic packet-level network model. It does not yet model bandwidth, topology beyond all-to-all broadcast, correlated network outages, clocks, partitions, or stochastic latency distributions.

## Run

Example from the repository root:

```python
from vla_team.team_simulator import (
    FaultInjection, FaultKind, NetworkConfig, SimulationConfig,
    run_team_simulation,
)

config = SimulationConfig(
    robot_ids=("robot-1", "robot-2", "robot-3"),
    goal_progress=6,
    max_steps=20,
    hazard_steps=(2, 5, 9),
    seed=2026,
    network=NetworkConfig(
        latency_steps=1,
        drop_every_nth_message=7,
        duplicate_every_nth_message=11,
        reverse_same_step_delivery=True,
    ),
)
faults = (
    FaultInjection(5, FaultKind.LOCAL_HAZARD_MISS, "sensor-r2", ("robot-2",)),
    FaultInjection(9, FaultKind.COMMON_HAZARD_MISS, "shared-visual-condition"),
)
trace = run_team_simulation(config, faults)
trace.write_json(
    "results/team-sim-online.json",
    "results/team-sim-ground-truth.json",
)
print(trace.task_success, trace.final_progress)
```

The online and ground-truth JSON files are deliberately separate. Never pass the ground-truth export to an online detector, diagnosis method, or agent policy.

## Tests

```bash
python -m unittest discover -s tests -p "test_vla_team_team_simulator.py" -v
```

The CI workflow also discovers the test via the `test_vla_team*.py` pattern.

## Limitations and next work

This implementation completes only the first deterministic simulator slice:
1. discrete-time agents and independent observation streams;
2. deterministic message transport with delay/drop/duplicate/reorder;
3. local and common-mode perception fault injection;
4. strict separation of online evidence and offline ground truth.

Still missing:
- a spatial/shared world with robot dynamics and action-dependent camera observations;
- stochastic and empirically calibrated common-cause factors;
- network topology, partitions, burst loss and correlated communication faults;
- VLA adapter integration into each simulated agent;
- temporal diagnosis, identifiability and uncertainty-driven response;
- safety supervisor, verified action constraints and actual role reassignment;
- closed-loop evaluation against task and safety baselines.

The `seed` is recorded for reproducibility and future stochastic extensions; v0.1 schedules are deterministic and currently do not consume randomness. This simulator is not evidence of VLA competence, causal diagnosis, physical safety, or a validated doctoral contribution.
