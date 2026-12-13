# Evidence-driven closed-loop supervisor v0.1

## Scope

`vla_team.closed_loop_supervisor` connects the noisy two-channel evidence
trace to an abstract team task loop. Unlike the v0.1 sensor experiment, the
online evidence now changes task commands and progress:

- a positive primary robot flag or positive independent cue stops all robots;
- an unavailable independent cue also stops the team (fail-closed);
- resumption requires a configurable number of consecutive all-clear steps;
- on each transition into STOPPED, the independent-monitor role rotates to
  another robot without claiming that any robot is faulty;
- on the transition into STOPPED, a bounded amount of each robot's most recent
  abstract progress is rolled back.

The monitor-role rotation is operational load redistribution only. It is not
fault isolation, role optimization, or proof that the new monitor has better
perception. Rollback is a simple task-progress abstraction, not a physical
motion reversal.

## API

```python
from vla_team.closed_loop_supervisor import (
    SupervisorConfig, run_closed_loop_supervision, evaluate_closed_loop,
)

closed_loop = run_closed_loop_supervision(
    sensor_trace,
    goal_progress=20,
    config=SupervisorConfig(
        persistent_alarm_steps=2,
        clear_steps_to_resume=2,
        rollback_progress_units=1,
    ),
)
report = evaluate_closed_loop(closed_loop)
```

The current implementation uses immediate fail-closed stopping on any positive
alarm or missing independent cue. The `persistent_alarm_steps` setting is
reserved in the configuration contract for a future policy comparison; it
does not delay the immediate stop. This is intentionally conservative and
should not be confused with a tuned operating point.

## Information boundary

Control decisions read only `EvidenceStep` fields: per-robot primary flags
and the independent cue. Ground-truth hazard labels are appended only after
the online decision for offline scoring. The online export omits actual hazard
labels; the separate ground-truth export carries them.

## Evaluation

`evaluate_closed_loop` reports offline unsafe attempts (a robot advanced on
a ground-truth hazard step), stopped fraction, rollback units, final progress
and task completion. Compare these with matched open-loop baselines on the
same sensor traces and seeds before interpreting trade-offs. Report both
unsafe attempts and task progress: a supervisor that never moves may have
zero unsafe attempts but is not a useful task solution.

## Limitations

- discrete progress task, no geometry, dynamics, collision model or robot;
- evidence noise is illustrative, not empirically calibrated;
- no shared environmental latent factor across primary and independent
  channels yet;
- role rotation is deterministic and not optimized;
- rollback is abstract and has no actuator or trajectory semantics;
- no formal safety guarantee, runtime assurance case, or physical deployment;
- this is a first closed-loop software baseline, not a validated research
  contribution.

The next evaluation step is a paired multi-seed comparison against open-loop,
OR-stop, and no-rollback/no-reassignment ablations, including confidence
intervals and sensitivity analysis.
