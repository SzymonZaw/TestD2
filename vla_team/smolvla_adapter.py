"""Optional LeRobot/SmolVLA inference adapter; no heavy imports in the core."""
from __future__ import annotations

from collections.abc import Callable, Mapping
import math
from typing import Any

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
    def from_pretrained(cls, batch_builder, checkpoint="lerobot/smolvla_base"):
        """Load policy and its matching LeRobot processor pipelines lazily."""
        try:
            import torch
            from lerobot.policies.factory import make_pre_post_processors
            from lerobot.policies.smolvla.modeling_smolvla import SmolVLAPolicy
        except ImportError:
            try:
                import torch
                from lerobot.policies.factory import make_pre_post_processors
                from lerobot.common.policies.smolvla.modeling_smolvla import SmolVLAPolicy
            except ImportError as exc:
                raise ImportError(
                    'Install a compatible LeRobot checkout with SmolVLA dependencies '
                    '(official setup: pip install -e ".[smolvla]")'
                ) from exc

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        policy = SmolVLAPolicy.from_pretrained(checkpoint).to(device).eval()
        preprocessor, postprocessor = make_pre_post_processors(
            policy.config,
            checkpoint,
            preprocessor_overrides={"device_processor": {"device": str(device)}},
        )
        return cls(policy, batch_builder, preprocessor, postprocessor, checkpoint)

    @property
    def model_id(self):
        return f"lerobot-smolvla:{self._checkpoint}"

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
        raw_action = self._policy.select_action(batch)
        action = self._postprocessor(raw_action)
        action_chunk, shape = self._flatten_action(action)
        proposal = VLAActionProposal(
            episode_id=observation.episode_id, robot_id=observation.robot_id,
            step_index=observation.step_index, model_id=self.model_id,
            action={"action_chunk": action_chunk,
                    "action_shape": "x".join(str(size) for size in shape) if shape else "scalar"},
        )
        validate_adapter_output(observation, proposal)
        return proposal
