# S1.2 — MuJoCo physics backend with monitoring and diagnosis

**Status:** optional research backend, v0.1. Install `requirements.txt` first, then
`pip install -r requirements-simulation.txt`.

## Run

RGB rendering (requires a working OpenGL context; on headless Linux configure
MuJoCo's EGL/OSMesa backend as appropriate):

```bash
python scripts/run_mujoco_team_simulator.py --fault shared --steps 120
```

Headless physics smoke run (no RGB frames; camera channel is explicitly replaced
by a geometric proxy and must not be reported as visual perception):

```bash
python scripts/run_mujoco_team_simulator.py --headless --fault local --steps 60
```

## Integration

- MuJoCo advances two planar robots using position actuators and collision geometry.
- Rendered mode creates overhead RGB observations; local/shared camera dropout
  interventions mask the hazard region before the primary detector.
- A separate simulated range channel supplies independent proximity evidence.
- Every step is passed to `EvidenceStep` and the existing
  `diagnose_temporal_evidence`; the fail-closed online supervisor stops on
  positive or unavailable hazard evidence and resumes only after consecutive
  clear steps.
- Offline positions, injected causes and unsafe-proximity labels are stored in
  `ground_truth.json`; they are not part of `online.json`.

## Proposal-only VLA adapter hook

The Python API accepts one `VLAAdapter` per robot:

```python
from vla_team.mujoco_team_simulator import MujocoConfig, run_mujoco_team_episode
from vla_team.vla_interface import DeterministicStubVLA

adapters = {
    "robot-1": DeterministicStubVLA("test-only-a"),
    "robot-2": DeterministicStubVLA("test-only-b"),
}
result = run_mujoco_team_episode(
    MujocoConfig(max_steps=20), render=True, vla_adapters=adapters
)
proposals = [step["vla_proposals"] for step in result["online"]["steps"]]
```

For a real SmolVLA adapter, construct two independent `LeRobotSmolVLAAdapter`
instances with valid, audited checkpoint pre/post-processors and pass them in
the same mapping. The simulator supplies each adapter an overhead-camera local
RGB crop and a two-value planar position state. Checkpoint feature compatibility
and normalization must be validated before inference. Adapter output is logged
as a proposal only (`execution_status=proposal_only_not_executed`). It does not
control MuJoCo actuators; the evidence supervisor remains the source of
advance/hold commands. Rendered RGB/OpenGL is required; the headless geometric
proxy is explicitly rejected as VLA input.

## Important limitations

This is a planar two-dimensional rigid-body simulation in MuJoCo, not a
validated model of a particular robot. The primary RGB detector is a red-pixel
baseline; no VLA inference is executed. The independent range cue is an idealized
simulated sensor. Camera fault injections are controlled interventions, not
measurements of natural error correlation. The supervisor is a research policy,
not a certified safety controller or collision-avoidance proof. Headless mode
does not generate images and cannot support visual-perception claims.

## Next validation

1. Test rendered camera geometry and image detector under the target CI/display backend.
2. Add calibrated sensor noise and physically meaningful camera extrinsics.
3. Connect a pinned VLA checkpoint through a proposal-only adapter.
4. Evaluate controller/monitor against OR, majority, no-monitor and fail-closed baselines.
5. Validate transfer on a real robot or independent benchmark before making physical claims.
