"""Optional LeRobot/SmolVLA inference adapter; no heavy imports in the core."""
from __future__ import annotations

from collections.abc import Callable, Mapping
import math
from typing import Any

from .vla_interface import VLAActionProposal, VLAObservation, validate_adapter_output


class LeRobotSmolVLAAdapter:
    """Wrap a pretrained LeRobot SmolVLA policy behind the research contract.

    batch_builder must create the checkpoint-specific, preprocessed LeRobot
    batch (RGB images, state, task, normalization and camera-name mapping).
    The adapter returns proposals only; it never executes robot commands.
    """

    def __init__(self, policy: Any, batch_builder: Callable[[VLAObservation], Mapping[str, Any]],
                 checkpoint: str = "lerobot/smolvla_base") -> None:
        if not callable(batch_builder):
            raise TypeError("batch_builder must be callable")
        if not isinstance(checkpoint, str) or not checkpoint.strip():
            raise ValueError("checkpoint must be a non-empty string")
        if not callable(getattr(policy, "select_action", None)):
            raise TypeError("policy must expose select_action(batch)")
        self._policy, self._batch_builder, self._checkpoint = policy, batch_builder, checkpoint
        if callable(getattr(policy, "eval", None)):
            policy.eval()

    @classmethod
    def from_pretrained(cls, batch_builder, checkpoint="lerobot/smolvla_base"):
        try:
            from lerobot.policies.smolvla.modeling_smolvla import SmolVLAPolicy
        except ImportError:
            try:
                from lerobot.common.policies.smolvla.modeling_smolvla import SmolVLAPolicy
            except ImportError as exc:
                raise ImportError(
                    'Install LeRobot with SmolVLA extras in a compatible checkout: '
                    'pip install -e ".[smolvla]"'
                ) from exc
        policy = SmolVLAPolicy.from_pretrained(checkpoint)
        return cls(policy, batch_builder, checkpoint)

    @property
    def model_id(self):
        return f"lerobot-smolvla:{self._checkpoint}"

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
        batch = self._batch_builder(observation)
        if not isinstance(batch, Mapping) or not batch:
            raise ValueError("batch_builder must return a non-empty mapping")
        raw_action = self._policy.select_action(batch)
        action_chunk, shape = self._flatten_action(raw_action)
        proposal = VLAActionProposal(
            episode_id=observation.episode_id, robot_id=observation.robot_id,
            step_index=observation.step_index, model_id=self.model_id,
            action={"action_chunk": action_chunk,
                    "action_shape": "x".join(str(size) for size in shape) if shape else "scalar"},
        )
        validate_adapter_output(observation, proposal)
        return proposal
