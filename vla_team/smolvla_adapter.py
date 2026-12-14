"""Optional LeRobot/SmolVLA inference adapter; no heavy imports in the core."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from contextlib import nullcontext
import math
from typing import Any

from .smolvla_normalization import validate_smolvla_normalization_processors
from .vla_interface import VLAActionProposal, VLAObservation, validate_adapter_output


class LeRobotSmolVLAAdapter:
    """Wrap a pretrained LeRobot SmolVLA policy behind the research contract.

    batch_builder converts a VLAObservation into the raw LeRobot feature mapping
    (RGB camera tensors, proprioceptive state and task). The checkpoint-specific
    preprocessor then performs feature renaming, normalization, batching,
    tokenization and device transfer. The postprocessor restores action units.
    The adapter returns proposals only; it never executes robot commands.
    """

    def __init__(
        self,
        policy: Any,
        batch_builder: Callable[[VLAObservation], Mapping[str, Any]],
        preprocessor: Callable[[Mapping[str, Any]], Mapping[str, Any]],
        postprocessor: Callable[[Any], Any],
        checkpoint: str = "lerobot/smolvla_base",
    ) -> None:
        for name, value in (("batch_builder", batch_builder),
                            ("preprocessor", preprocessor),
                            ("postprocessor", postprocessor)):
            if not callable(value):
                raise TypeError(f"{name} must be callable")
        if not isinstance(checkpoint, str) or not checkpoint.strip():
            raise ValueError("checkpoint must be a non-empty string")
        if not callable(getattr(policy, "select_action", None)):
            raise TypeError("policy must expose select_action(batch)")
        self._policy = policy
        self._batch_builder = batch_builder
        self._preprocessor = preprocessor
        self._postprocessor = postprocessor
        self._checkpoint = checkpoint
        if callable(getattr(policy, "eval", None)):
            policy.eval()

    @classmethod
    def from_pretrained(
        cls, batch_builder=None, checkpoint="lerobot/smolvla_base",
        rename_map=None, empty_cameras=1,
    ):
        """Load policy/processors, configuring masked slots for absent cameras.

        empty_cameras=1 is the documented SmolVLA setup for a two-camera
        dataset used with a three-camera base checkpoint. Missing visual keys
        are omitted from the batch; SmolVLA masks the corresponding image slot.
        """
        if isinstance(empty_cameras, bool) or not isinstance(empty_cameras, int) or empty_cameras < 0:
            raise ValueError("empty_cameras must be a non-negative integer")
        try:
            import torch
            from lerobot.configs.policies import PreTrainedConfig
            from lerobot.policies.smolvla.configuration_smolvla import SmolVLAConfig
            from lerobot.policies.smolvla.modeling_smolvla import SmolVLAPolicy
            from lerobot.policies.smolvla import processor_smolvla as _smolvla_processors
            from lerobot.processor import PolicyProcessorPipeline
            from lerobot.processor.converters import (
                batch_to_transition,
                policy_action_to_transition,
                transition_to_batch,
                transition_to_policy_action,
            )
            from lerobot.utils.constants import (
                POLICY_POSTPROCESSOR_DEFAULT_NAME,
                POLICY_PREPROCESSOR_DEFAULT_NAME,
            )
        except ImportError:
            try:
                import torch
                from lerobot.configs.policies import PreTrainedConfig
                from lerobot.common.policies.smolvla.configuration_smolvla import SmolVLAConfig
                from lerobot.common.policies.smolvla.modeling_smolvla import SmolVLAPolicy
                from lerobot.common.policies.smolvla import processor_smolvla as _smolvla_processors
                from lerobot.processor import PolicyProcessorPipeline
                from lerobot.processor.converters import (
                    batch_to_transition,
                    policy_action_to_transition,
                    transition_to_batch,
                    transition_to_policy_action,
                )
                from lerobot.utils.constants import (
                    POLICY_POSTPROCESSOR_DEFAULT_NAME,
                    POLICY_PREPROCESSOR_DEFAULT_NAME,
                )
            except ImportError as exc:
                raise ImportError(
                    'Install a compatible LeRobot checkout with SmolVLA dependencies '
                    '(official setup: pip install -e ".[smolvla]")'
                ) from exc

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        # config.json includes the discriminator field "type". Load through
        # the registry-aware base class so Draccus can select SmolVLAConfig;
        # calling SmolVLAConfig.from_pretrained() directly rejects that field.
        policy_config = PreTrainedConfig.from_pretrained(checkpoint)
        if not isinstance(policy_config, SmolVLAConfig):
            raise TypeError(
                f"Expected SmolVLAConfig for {checkpoint!r}, "
                f"got {type(policy_config).__name__}"
            )
        # The checkpoint was trained with CUDA, but this smoke test may run on
        # CPU-only machines. Set the config device before constructing policy.
        policy_config.device = str(device)
        policy_config.empty_cameras = empty_cameras
        policy = SmolVLAPolicy.from_pretrained(
            checkpoint, config=policy_config
        ).to(device).eval()
        # Load the two saved pipelines directly. The global policy factory imports
        # every LeRobot policy family and environment, which is unnecessary here.
        preprocessor = PolicyProcessorPipeline.from_pretrained(
            pretrained_model_name_or_path=checkpoint,
            config_filename=POLICY_PREPROCESSOR_DEFAULT_NAME + ".json",
            overrides={"device_processor": {"device": str(device)}},
            to_transition=batch_to_transition,
            to_output=transition_to_batch,
        )
        postprocessor = PolicyProcessorPipeline.from_pretrained(
            pretrained_model_name_or_path=checkpoint,
            config_filename=POLICY_POSTPROCESSOR_DEFAULT_NAME + ".json",
            overrides={},
            to_transition=policy_action_to_transition,
            to_output=transition_to_policy_action,
        )
        # Fail closed: LeRobot can silently pass tensors through when canonical
        # normalization keys are absent from the saved processor artifacts.
        validate_smolvla_normalization_processors(policy.config, preprocessor, postprocessor)
        if batch_builder is None:
            from .smolvla_dataset import build_smolvla_batch
            input_features = getattr(policy.config, "input_features", None)
            if not isinstance(input_features, Mapping) or not input_features:
                raise ValueError("loaded SmolVLA checkpoint does not expose input_features")
            batch_builder = lambda observation: build_smolvla_batch(
                observation.observation, input_features, rename_map
            )
        adapter = cls(policy, batch_builder, preprocessor, postprocessor, checkpoint)
        adapter._device = device
        adapter._config = policy.config
        adapter._input_features = getattr(policy.config, "input_features", {})
        adapter._empty_cameras = empty_cameras
        return adapter

    @property
    def config(self):
        return getattr(self, "_config", getattr(self._policy, "config", None))

    @property
    def input_features(self):
        return getattr(self, "_input_features", getattr(self.config, "input_features", {}))

    @property
    def device(self):
        return getattr(self, "_device", None)

    @property
    def model_id(self):
        return f"lerobot-smolvla:{self._checkpoint}"

    @property
    def last_action_diagnostics(self):
        """Raw model output and postprocessed proposal from the latest inference."""
        return getattr(self, "_last_action_diagnostics", None)

    def reset(self) -> None:
        """Reset the policy action queue at an episode boundary, when supported."""
        reset = getattr(self._policy, "reset", None)
        if callable(reset):
            reset()

    @staticmethod
    def _flatten_action(value):
        if callable(getattr(value, "detach", None)):
            value = value.detach()
        if callable(getattr(value, "cpu", None)):
            value = value.cpu()
        shape = tuple(int(size) for size in getattr(value, "shape", ()))
        if callable(getattr(value, "tolist", None)):
            value = value.tolist()
        flat = []

        def visit(item):
            if isinstance(item, (list, tuple)):
                for child in item:
                    visit(child)
            else:
                if isinstance(item, bool) or not isinstance(item, (int, float)):
                    raise ValueError("action output must contain only numeric values")
                number = float(item)
                if not math.isfinite(number):
                    raise ValueError("action output must contain finite values")
                flat.append(number)

        visit(value)
        if not flat:
            raise ValueError("action output must not be empty")
        return tuple(flat), shape

    def propose(self, observation):
        if not isinstance(observation, VLAObservation):
            raise TypeError("observation must be a VLAObservation")
        raw_batch = self._batch_builder(observation)
        if not isinstance(raw_batch, Mapping) or not raw_batch:
            raise ValueError("batch_builder must return a non-empty mapping")
        batch = self._preprocessor(raw_batch)
        if not isinstance(batch, Mapping) or not batch:
            raise ValueError("preprocessor must return a non-empty mapping")
        try:
            import torch
            inference_context = torch.inference_mode()
        except ImportError:
            inference_context = nullcontext()
        with inference_context:
            raw_action = self._policy.select_action(batch)
            raw_chunk, raw_shape = self._flatten_action(raw_action)
            action = self._postprocessor(raw_action)
        action_chunk, shape = self._flatten_action(action)
        # Preserve both representations for an explicit normalization audit.
        # These are diagnostic values only; neither is executed on hardware.
        postprocessor_action_stats = None
        for step in getattr(self._postprocessor, "steps", ()):
            stats = getattr(step, "stats", None)
            if isinstance(stats, Mapping) and isinstance(stats.get("action"), Mapping):
                def as_plain(value):
                    if callable(getattr(value, "detach", None)):
                        value = value.detach()
                    if callable(getattr(value, "cpu", None)):
                        value = value.cpu()
                    if callable(getattr(value, "tolist", None)):
                        value = value.tolist()
                    return value
                postprocessor_action_stats = {
                    str(name): as_plain(value)
                    for name, value in stats["action"].items()
                    if name in {"min", "max", "mean", "std", "q01", "q99", "q10", "q90"}
                }
                break
        self._last_action_diagnostics = {
            "model_raw_output": list(raw_chunk),
            "model_raw_shape": "x".join(str(size) for size in raw_shape) if raw_shape else "scalar",
            "postprocessed_output": list(action_chunk),
            "postprocessed_shape": "x".join(str(size) for size in shape) if shape else "scalar",
            "postprocessor_class": type(self._postprocessor).__name__,
            "postprocessor_steps": [type(step).__name__ for step in getattr(self._postprocessor, "steps", ())],
            "postprocessor_action_stats": postprocessor_action_stats,
        }
        proposal = VLAActionProposal(
            episode_id=observation.episode_id, robot_id=observation.robot_id,
            step_index=observation.step_index, model_id=self.model_id,
            action={"action_chunk": action_chunk,
                    "action_shape": "x".join(str(size) for size in shape) if shape else "scalar"},
        )
        validate_adapter_output(observation, proposal)
        return proposal
