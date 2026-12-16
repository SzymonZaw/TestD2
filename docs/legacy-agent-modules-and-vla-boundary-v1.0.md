# Legacy agent modules and VLA research boundary

The following root-level modules belong to the earlier Sentinel/browser-agent
experiments. They are retained for reproducibility and are not imported by the
active `vla_team/` research path:

- `agent_runtime.py`: bounded browser-agent proposal loop. It is not a
  multi-robot VLA runtime and does not diagnose perception faults.
- `behavior_oracle.py`: browser-task action-contract evaluator. Its task
  contracts are not evidence about robot-team behavior.
- `api_usage.py`: optional SQLite accounting for external model API usage.
  It is generic infrastructure, not a doctoral research component.

Do not delete or move these modules without checking historical scripts,
notebooks and test entry points. Their continued presence does not mean they
are part of the current dissertation implementation.

## API usage ledger update

New integrations should call `reserve_request_with_date()` and retain the
returned `ApiUsageReservation`. Pass `reservation.usage_date` to
`record_tokens(..., usage_date=...)` after the provider response. This keeps
token accounting attached to the UTC date of reservation even if the request
crosses midnight. The older `reserve_request()` integer API remains available
for compatibility; without an explicit date, `record_tokens()` attributes
usage to the current UTC day.

## Offline team behavior oracle

The VLA-specific evaluator is `vla_team.team_behavior_oracle`. It audits
recorded decisions against explicit invariants and optional offline ground
truth. Ground-truth labels must remain outside the online diagnosis and
allocator path. The oracle checks fail-closed hold conditions, role/owner
consistency, non-exclusion under ambiguous/unknown diagnosis, and false
exclusions where offline labels are available.

This is an evaluation aid, not a formal safety proof, physical collision
checker, or evidence of real-robot safety. The browser-specific
`behavior_oracle.py` remains unchanged for legacy reproducibility.
