# Safety Gateway v0.1

## Purpose

`vla_team.safety_gateway.SafetyGateway` is a deterministic, fail-closed filter
between a VLA proposal and a future executor. It returns APPROVE, REJECT, or
HOLD. It has no actuator or simulator callback and never executes an action.

## Inputs

- robot-specific `SafetyLimits`: named action bounds, optional state bounds,
  required state keys, maximum state age, and optional per-channel action
  slew/delta limits;
- `VLAActionProposal`: identity and model provenance;
- `SafetyState`: episode, robot, step, timestamp, and finite numeric state;
- explicit named numeric `action` mapping produced by a caller-owned action
  mapper. The gateway never guesses action dimensions, joint names, order, or units.

## Decision semantics

- **APPROVE** only if proposal and state identities match, state is fresh,
  required state is present, all configured state/action envelopes hold, action
  channels match exactly, and configured action-delta limits hold.
- **HOLD** for missing/stale/mismatched state, malformed or mismatched proposal,
  action schema mismatch, non-monotonic/replayed step, or unavailable inputs.
- **REJECT** for a numeric state/action outside the configured envelope or
  configured action-delta violation.
- A non-approved decision has no `approved_action`. Every decision reports
  `execution_status=not_executed`.

The step is consumed after evaluation to prevent replay, including after a
REJECT/HOLD result. Start a new episode with `reset_episode`.

## Safety and research limitations

This is a software policy filter over user-supplied numeric envelopes, not a
formal safety shield, verified controller, collision checker, or proof of
invariance. Limits must be derived and validated for the robot, task, units,
actuator dynamics, and environment. The v0.1 interface checks only explicitly
configured scalar constraints; it does not reason about geometry, contact,
multi-robot collision, reachability, barrier functions, or actuator latency.
APPROVE means only that configured checks passed. It is not a guarantee of
physical safety. This module does not integrate into `TeamMonitoringRunner`
or execute proposals.
