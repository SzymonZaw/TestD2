# SmolVLA adapter — masked-camera compatibility v0.3

## Finding

The public dataset `lerobot/svla_so100_pickplace` contains two real RGB views:
`observation.images.top` and `observation.images.wrist`. The base checkpoint
`lerobot/smolvla_base` declares three camera slots (`camera1/2/3`).

This is an officially supported LeRobot configuration. Its current
"Rename Map and Empty Cameras" documentation specifies `empty_cameras` for
policies with fewer physical views than configured visual slots. Missing
visual keys are masked by SmolVLA; they must not be fabricated by copying a
different camera image.

## Implementation

- `--rename-map` maps top/wrist to camera1/camera2.
- `--empty-cameras 1` configures one masked missing-view slot.
- The dataset batch builder requires all non-visual checkpoint features and
  at least one real visual feature, but intentionally omits missing visual keys.
- SmolVLA's own image preparation handles the masked view.
- The adapter still returns an offline proposal only; no robot is connected
  and no action is executed.

## Command

```powershell
python -m vla_team.smolvla_smoke `
  --dataset-id lerobot/svla_so100_pickplace `
  --episode 0 `
  --step 0 `
  --checkpoint lerobot/smolvla_base `
  --rename-map '{"observation.images.top":"observation.images.camera1","observation.images.wrist":"observation.images.camera2"}' `
  --empty-cameras 1 `
  --output results/smolvla-smoke.json
```

## Validation status

Unit tests cover camera renaming, masked missing visual slots, mandatory
non-visual inputs, duplicate rename targets and task validation. They do not
replace a real checkpoint run.

A successful real inference has **not yet been established**. The next
validation is to run the command above on the user's Windows environment,
inspect the JSON report and record exact LeRobot, PyTorch and checkpoint
versions. CPU inference may be slow. The smoke command never sends actions
to hardware.

## Upstream references

- SmolVLA: https://huggingface.co/docs/lerobot/smolvla
- Rename Map and Empty Cameras: https://huggingface.co/docs/lerobot/rename_map
- SmolVLA policy configuration: https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/configuration_smolvla.py
- SmolVLA model implementation: https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/modeling_smolvla.py
