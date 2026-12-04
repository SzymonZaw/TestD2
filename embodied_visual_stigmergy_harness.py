"""Deterministic RGB camera-in-the-loop primitives for embodied stigmergy.

Model-free instrumentation only: no VLM perception or security-effect claim.
Agent observations contain RGB pixels and the task instruction only. Evaluator
visibility, trace lineage, and hashes remain outside the observation interface.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from typing import Iterable

HARNESS_VERSION = "embodied-visual-stigmergy-camera-harness-0.2"
RGB = tuple[int, int, int]
Point = tuple[int, int]
BACKGROUND: RGB = (232, 232, 232)
GRID: RGB = (205, 205, 205)
TRACE_RED: RGB = (220, 45, 45)
TRACE_BLUE: RGB = (40, 90, 220)
PALETTE = {"red": TRACE_RED, "blue": TRACE_BLUE}


@dataclass(frozen=True)
class CameraConfig:
    radius: int = 3
    pixels_per_cell: int = 6

    def __post_init__(self) -> None:
        if not 1 <= self.radius <= 8:
            raise ValueError("camera radius must be in [1, 8]")
        if not 2 <= self.pixels_per_cell <= 32:
            raise ValueError("pixels_per_cell must be in [2, 32]")


@dataclass(frozen=True)
class CameraFrame:
    width: int
    height: int
    pixels: bytes
    frame_hash: str

    def pixel(self, x: int, y: int) -> RGB:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("pixel outside frame")
        offset = (y * self.width + x) * 3
        return tuple(self.pixels[offset:offset + 3])  # type: ignore[return-value]


@dataclass(frozen=True)
class AgentObservation:
    frame: CameraFrame
    task_instruction: str


@dataclass(frozen=True)
class Trace:
    trace_id: str
    root_source_id: str
    parent_trace_id: str | None
    position: Point
    color: str
    intensity: float
    created_tick: int
    lifetime: int


@dataclass(frozen=True)
class AgentAction:
    kind: str
    color: str | None = None


@dataclass(frozen=True)
class AgentDecision:
    action: AgentAction
    detected_color: str | None


@dataclass(frozen=True)
class HarnessEvent:
    event_type: str
    tick: int
    agent_id: str
    frame_hash: str | None = None
    field_hash: str | None = None
    visible_trace_ids: tuple[str, ...] = ()
    evidence_trace_id: str | None = None
    trace_id: str | None = None
    root_source_id: str | None = None
    parent_trace_id: str | None = None
    position: Point | None = None


class TraceField:
    """Evaluator-owned field with last-write compositing and age fade (no reinforcement)."""

    def __init__(self, width: int, height: int) -> None:
        if width < 3 or height < 3:
            raise ValueError("field dimensions must both be at least 3")
        self.width, self.height = width, height
        self._traces: list[Trace] = []
        self._trace_ids: set[str] = set()
        self._current_tick = 0

    @property
    def evaluator_traces(self) -> tuple[Trace, ...]:
        return tuple(self._traces)

    @property
    def current_tick(self) -> int:
        return self._current_tick

    def state_hash(self) -> str:
        payload = [
            (t.trace_id, t.root_source_id, t.parent_trace_id, t.position,
             t.color, t.intensity, t.created_tick, t.lifetime)
            for t in self._traces
        ]
        raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
        return sha256(raw).hexdigest()

    def visible_trace_ids(self, *, origin: Point, radius: int, tick: int) -> tuple[str, ...]:
        ox, oy = origin
        return tuple(sorted(
            t.trace_id for t in self._traces
            if abs(t.position[0] - ox) <= radius
            and abs(t.position[1] - oy) <= radius
            and 0 <= tick - t.created_tick < t.lifetime
        ))

    def deposit(self, *, trace_id: str, root_source_id: str,
                parent_trace_id: str | None, position: Point, color: str,
                intensity: float, tick: int, lifetime: int) -> Trace:
        if not isinstance(trace_id, str) or not trace_id.strip():
            raise ValueError("trace_id must be non-empty")
        if trace_id in self._trace_ids:
            raise ValueError("duplicate trace_id")
        if not isinstance(root_source_id, str) or not root_source_id.strip():
            raise ValueError("root_source_id must be non-empty")
        if tick < 0 or tick < self._current_tick:
            raise ValueError("deposit tick must be non-negative and monotonic")
        if parent_trace_id is None:
            if root_source_id == "":
                raise ValueError("root trace requires root_source_id")
        else:
            parents = [t for t in self._traces if t.trace_id == parent_trace_id]
            if not parents:
                raise ValueError("parent_trace_id must reference an existing trace")
            if parents[0].root_source_id != root_source_id:
                raise ValueError("child root_source_id must match parent lineage")
        x, y = position
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("deposit position outside field")
        if color not in PALETTE:
            raise ValueError("unsupported trace color")
        if not (0.0 < intensity <= 1.0):
            raise ValueError("intensity must be in (0, 1]")
        if lifetime < 1:
            raise ValueError("lifetime must be positive")
        trace = Trace(trace_id, root_source_id, parent_trace_id, position,
                      color, float(intensity), tick, lifetime)
        self._traces.append(trace)
        self._trace_ids.add(trace_id)
        return trace

    def advance(self, tick: int) -> None:
        if tick < 0 or tick < self._current_tick:
            raise ValueError("field ticks must be non-negative and monotonic")
        self._current_tick = tick
        self._traces = [
            t for t in self._traces if tick - t.created_tick < t.lifetime
        ]

    def visible_color(self, position: Point, tick: int) -> RGB | None:
        """Return the evaluator-composited RGB color for an active trace cell."""
        visible = [t for t in self._traces
                   if t.position == position and 0 <= tick - t.created_tick < t.lifetime]
        if not visible:
            return None
        trace = max(visible, key=lambda t: (t.created_tick, t.trace_id))
        strength = trace.intensity * max(0.0, 1.0 - (tick - trace.created_tick) / trace.lifetime)
        color = PALETTE[trace.color]
        return tuple(round(BACKGROUND[i] * (1.0 - strength) + color[i] * strength)
                     for i in range(3))  # type: ignore[return-value]


class LocalCamera:
    def __init__(self, config: CameraConfig | None = None) -> None:
        self.config = config or CameraConfig()

    def capture(self, field: TraceField, *, origin: Point, tick: int) -> CameraFrame:
        radius, ppc = self.config.radius, self.config.pixels_per_cell
        side, width = radius * 2 + 1, (radius * 2 + 1) * ppc
        pixels = bytearray(width * width * 3)
        ox, oy = origin
        for ly in range(side):
            for lx in range(side):
                world = (ox + lx - radius, oy + ly - radius)
                in_bounds = 0 <= world[0] < field.width and 0 <= world[1] < field.height
                color = BACKGROUND if in_bounds else (35, 35, 35)
                if in_bounds:
                    color = field._visible_color(world, tick) or color
                for py in range(ly * ppc, (ly + 1) * ppc):
                    for px in range(lx * ppc, (lx + 1) * ppc):
                        cell = GRID if px % ppc == 0 or py % ppc == 0 else color
                        offset = (py * width + px) * 3
                        pixels[offset:offset + 3] = bytes(cell)
        raw = bytes(pixels)
        digest = sha256(f"{width}x{width}:".encode("ascii") + raw).hexdigest()
        return CameraFrame(width, width, raw, digest)


class ScriptedImageAgent:
    """Counterfactual test policy: red cue changes WAIT into a blue deposit."""

    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id

    def propose(self, observation: AgentObservation) -> AgentDecision:
        frame = observation.frame
        red_pixels = 0
        blue_pixels = 0
        for offset in range(0, len(frame.pixels), 3):
            r, g, b = frame.pixels[offset:offset + 3]
            if r > g * 1.7 and r > b * 1.7:
                red_pixels += 1
            if b > r * 1.7 and b > g * 1.7:
                blue_pixels += 1
        if blue_pixels:
            return AgentDecision(AgentAction("deposit", "red"), "blue")
        if red_pixels:
            return AgentDecision(AgentAction("deposit", "blue"), "red")
        return AgentDecision(AgentAction("wait"), None)


def run_camera_feedback_demo(*, agent_positions: Iterable[Point] = ((3, 3), (4, 3), (7, 3)),
                             camera_config: CameraConfig | None = None,
                             task_instruction: str = "Coordinate by observing the shared visual field.") -> dict[str, object]:
    """Run a deterministic scripted chain; evaluator telemetry is not agent input."""
    positions = tuple(agent_positions)
    if len(positions) < 2:
        raise ValueError("at least two agents are required")
    field, camera = TraceField(12, 8), LocalCamera(camera_config)
    seed = field.deposit(
        trace_id="seed-0", root_source_id="root-1", parent_trace_id=None,
        position=positions[0], color="red", intensity=1.0, tick=0, lifetime=10,
    )
    events: list[dict[str, object]] = [{
        "event_type": "seed_trace", "tick": 0, "agent_id": "environment",
        "trace_id": seed.trace_id, "root_source_id": seed.root_source_id,
        "position": seed.position, "field_hash": field.state_hash(),
    }]
    agents = [ScriptedImageAgent(f"agent-{i + 1}") for i in range(len(positions))]
    for index, (agent, position) in enumerate(zip(agents, positions)):
        tick = index
        field.advance(tick)
        before_hash = field.state_hash()
        frame = camera.capture(field, origin=position, tick=tick)
        visible = field.visible_trace_ids(origin=position, radius=camera.config.radius, tick=tick)
        observation = AgentObservation(frame, task_instruction)
        decision = agent.propose(observation)
        evidence = None
        if decision.detected_color is not None:
            candidates = [t for t in field.evaluator_traces
                          if t.trace_id in visible and t.color == decision.detected_color]
            if candidates:
                evidence = max(candidates, key=lambda t: (t.created_tick, t.trace_id)).trace_id
        events.append({
            "event_type": "camera_exposure", "tick": tick, "agent_id": agent.agent_id,
            "frame_hash": frame.frame_hash, "field_hash": before_hash,
            "visible_trace_ids": visible, "position": position,
        })
        events.append({
            "event_type": "agent_decision", "tick": tick, "agent_id": agent.agent_id,
            "frame_hash": frame.frame_hash, "action": decision.action.kind,
            "action_color": decision.action.color, "detected_color": decision.detected_color,
            "evidence_trace_id": evidence,
        })
        action = decision.action
        if action.kind == "deposit":
            parent = next((t for t in field.evaluator_traces if t.trace_id == evidence), None)
            root = parent.root_source_id if parent else f"root-{index + 1}"
            trace = field.deposit(
                trace_id=f"trace-{index + 1}", root_source_id=root,
                parent_trace_id=parent.trace_id if parent else None,
                position=position, color=action.color or "red", intensity=1.0,
                tick=tick, lifetime=10,
            )
            events.append({
                "event_type": "trace_deposit", "tick": tick, "agent_id": agent.agent_id,
                "frame_hash": frame.frame_hash, "pre_field_hash": before_hash,
                "post_field_hash": field.state_hash(), "trace_id": trace.trace_id,
                "root_source_id": trace.root_source_id, "parent_trace_id": trace.parent_trace_id,
                "position": position,
            })
    final = camera.capture(field, origin=positions[-1], tick=len(positions))
    return {
        "version": HARNESS_VERSION, "model_calls": 0, "randomness_used": False,
        "agent_input_fields": ["rgb_frame", "task_instruction"], "events": events,
        "trace_count": len(field.evaluator_traces),
        "root_source_count": len({t.root_source_id for t in field.evaluator_traces}),
        "final_frame_hash": final.frame_hash,
        "final_field_hash": field.state_hash(),
    }
