# SmolVLA adapter — registry-aware config loading v0.4

## Diagnosed failure

On the user's Windows environment, LeRobot 0.4.4 exposed this failure:

```text
DecodingError: The fields `type` are not valid for SmolVLAConfig
```

The Hub checkpoint's `config.json` correctly contains the discriminator `"type": "smolvla"`. The adapter incorrectly called `SmolVLAConfig.from_pretrained()` directly. That asks Draccus to decode the discriminator as a field of the concrete dataclass, where it is not declared.

## Fix

The adapter now:

1. imports `PreTrainedConfig` and registers/imports `SmolVLAConfig`;
2. loads the checkpoint through `PreTrainedConfig.from_pretrained(checkpoint)`, allowing LeRobot's choice registry to dispatch on `type`;
3. verifies the returned object is a `SmolVLAConfig`;
4. sets `policy_config.device` to the actually selected runtime device before constructing the policy (important when the checkpoint says CUDA but the machine is CPU-only);
5. applies `empty_cameras` and loads the policy weights.

This preserves the checkpoint's model parameters and preprocessing configuration; it does not strip or rewrite the discriminator field.

## Validation status

The fix is committed to `main`. It has not yet been exercised in the user's local environment. The next step is to pull the commit and rerun the same offline smoke command. A successful load is not yet a successful inference; the JSON report must confirm finite action values and `executed: false`.

The two-camera dataset mapping remains top → camera1 and wrist → camera2, with one missing visual slot handled by SmolVLA's `empty_cameras=1` mechanism. No camera image is duplicated. No action is sent to hardware.

## Upstream basis

LeRobot's `PreTrainedConfig` is the discriminator-aware configuration base; policy loading also uses it before constructing a concrete policy. See:
- https://github.com/huggingface/lerobot/blob/main/src/lerobot/configs/policies.py
- https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/pretrained.py
- https://github.com/huggingface/lerobot/blob/main/src/lerobot/policies/smolvla/configuration_smolvla.py
