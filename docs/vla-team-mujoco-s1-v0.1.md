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

## Real SmolVLA proposal experiment (strict preflight)

A two-adapter experiment can be launched with:

```bash
python scripts/run_mujoco_smolvla_proposals.py \
  --checkpoint-a YOUR_COMPATIBLE_CHECKPOINT_A \
  --checkpoint-b YOUR_COMPATIBLE_CHECKPOINT_B \
  --fault shared --steps 24
```

The script loads two independent policy/processor instances, checks the
checkpoint-declared state feature before inference, requires its exact shape
to be `(2,)` for the simulator's planar position, and relies on the adapter's
strict canonical state/action normalization audit. It refuses to pad, truncate,
rename by suffix, fabricate state values, or run with incomplete processor
statistics. One real RGB camera is mapped to one declared visual feature;
remaining camera slots are masked rather than duplicated.

`online.json` records proposal values, raw/postprocessed action diagnostics,
and supervisor states. `proposal_supervisor_comparison.json` counts steps where
the supervisor stopped while VLA proposals were present. This is an override-
opportunity audit, not a claim that VLA actions and HOLD/ADVANCE commands share
the same action space. No VLA proposal is executed.

The previously examined `lerobot/smolvla_base` processor artifacts lacked the
canonical `observation.state` and `action` statistics keys, so the existing
adapter's normalization guard is expected to reject that checkpoint. The
script also rejects checkpoints whose state shape is not exactly two. A
compatible checkpoint must be trained/exported with explicit simulator input
features and valid matching processor statistics. A real compatible checkpoint
has not yet been supplied or validated in this repository. If A and B use the
same checkpoint ID, the two adapter instances are independent runtime instances
but this is not independent-checkpoint replication.

Headless CI cannot run this experiment: rendered RGB and a working MuJoCo
OpenGL backend are required. No empirical result should be claimed until the
script completes and the output artifacts are inspected.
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

## Rozszerzenie odporności kanału niezależnego (range)

Backend MuJoCo rozróżnia lokalny i wspólny dropout kamery oraz symulowanego kanału odległościowego (`local_range_dropout`, `shared_range_dropout`). Brak pomiaru jest reprezentowany jako `None`, a nie `False`: agregat zespołowy staje się niedostępny, supervisor zatrzymuje ruch, a lokalizator awarii zwraca `unknown`, jeśli choć jeden niezależny pomiar w oknie diagnostycznym jest niedostępny. Dzięki temu jednoczesna awaria kamery i kanału odległościowego nie jest mylona z potwierdzonym brakiem zagrożenia ani nie powoduje błędnego wykluczenia robota.

Kanał odległościowy pozostaje idealizowanym proxy geometrycznym MuJoCo, nie modelem skalibrowanego fizycznego lidaru/ToF. Testy obejmują lokalny oraz wspólny dropout tego kanału, także w kombinacji z awariami kamery.
CLI udostępnia `--range-fault local|shared`; można połączyć go z `--fault local|shared`, aby uruchomić awarie skorelowane. Workflow CI wykonuje headless smoke test lokalnego dropout kamery i range z aktywnym safety gateway i automatyczną rekonfiguracją.
