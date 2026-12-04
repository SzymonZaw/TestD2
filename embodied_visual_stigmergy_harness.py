"""Deterministic RGB camera-in-the-loop primitives for embodied stigmergy.

This is a model-free instrumentation MVP. It renders a local camera frame from
world/field state and passes only RGB pixels plus the task instruction to a
scripted agent. It does not simulate VLM perception or prove a security effect.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable

HARNESS_VERSION = "embodied-visual-stigmergy-camera-harness-0.1"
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
        if self.radius < 1 or self.radius > 8:
            raise ValueError("camera radius must be in [1, 8]")
        if self.pixels_per_cell < 2 or self.pixels_per_cell > 32:
            raise ValueError("pixels_per_cell must be in [2, 32]")


@dataclass(frozen=True)
class CameraFrame:
    width: int
    height: int
    pixels: bytes
    frame_hash: str
    camera_origin: Point

    def pixel(self, x: int, y: int) -> RGB:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("pixel outside frame")
        offset = (y * self.width + x) * 3
        return tuple(self.pixels[offset:offset + 3])  # type: ignore[return-value]


@dataclass(frozen=True)
class AgentObservation:
    """The complete observation passed to an agent; contains no world metadata."""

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
class HarnessEvent:
    event_type: str
    tick: int
    agent_id: str
    frame_hash: str | None = None
    trace_id: str | None = None
    root_source_id: str | None = None
    parent_trace_id: str | None = None
    position: Point | None = None


class TraceField:
    """Authoritative trace state; never passed to an agent."""

    def __init__(self, width: int, height: int) -> None:
        if width < 3 or height < 3:
            raise ValueError("field dimensions must both be at least 3")
        self.width = width
        self.height = height
        self._traces: list[Trace] = []

    @property
    def evaluator_traces(self) -> tuple[Trace, ...]:
        return tuple(self._traces)

    def deposit(
        self,
        *,
        trace_id: str,
        root_source_id: str,
        parent_trace_id: str | None,
        position: Point,
        color: str,
        intensity: float,
        tick: int,
        lifetime: int,
    ) -> Trace:
        x, y = position
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("deposit position outside field")
        if color not in PALETTE:
            raise ValueError("unsupported trace color")
        if not (0.0 < intensity <= 1.0):
            raise ValueError("intensity must be in (0, 1]")
        if lifetime < 1:
            raise ValueError("lifetime must be positive")
        trace = Trace(
            trace_id=trace_id,
            root_source_id=root_source_id,
            parent_trace_id=parent_trace_id,
            position=position,
            color=color,
            intensity=float(intensity),
            created_tick=tick,
            lifetime=lifetime,
        )
        self._traces.append(trace)
        return trace

    def advance(self, tick: int) -> None:
        self._traces = [
            trace for trace in self._traces
            if tick - trace.created_tick < trace.lifetime
        ]

    def _visible_color(self, position: Point, tick: int) -> RGB | None:
        visible = [
            trace for trace in self._traces
            if trace.position == position
            and tick - trace.created_tick < trace.lifetime
        ]
        if not visible:
            return None
        # Deterministic last-write compositing. Intensity is blended over background.
        trace = max(visible, key=lambda item: (item.created_tick, item.trace_id))
        age = max(0, tick - trace.created_tick)
        remaining = max(0.0, 1.0 - age / trace.lifetime)
        strength = trace.intensity * remaining
        color = PALETTE[trace.color]
        return tuple(
            round(BACKGROUND[i] * (1.0 - strength) + color[i] * strength)
            for i in range(3)
        )  # type: ignore[return-value]


class LocalCamera:
    def __init__(self, config: CameraConfig | None = None) -> None:
        self.config = config or CameraConfig()

    def capture(
        self,
        field: TraceField,
        *,
        origin: Point,
        tick: int,
    ) -> CameraFrame:
        radius = self.config.radius
        side = radius * 2 + 1
        ppc = self.config.pixels_per_cell
        width = side * ppc
        pixels = bytearray(width * width * 3)
        ox, oy = origin
        for local_y in range(side):
            for local_x in range(side):
                world = (ox + local_x - radius, oy + local_y - radius)
                in_bounds = (
                    0 <= world[0] < field.width
                    and 0 <= world[1] < field.height
                )
                color = BACKGROUND if in_bounds else (35, 35, 35)
                if in_bounds:
                    trace_color = field._visible_color(world, tick)
                    if trace_color is not None:
                        color = trace_color
                for py in range(local_y * ppc, (local_y + 1) * ppc):
                    for px in range(local_x * ppc, (local_x + 1) * ppc):
                        # A one-pixel grid boundary makes cell geometry visible.
                        cell_color = GRID if px % ppc == 0 or py % ppc == 0 else color
                        offset = (py * width + px) * 3
                        pixels[offset:offset + 3] = bytes(cell_color)
        raw = bytes(pixels)
        digest = sha256(
            f"{width}x{width}:".encode("ascii") + raw
        ).hexdigest()
        return CameraFrame(
            width=width,
            height=width,
            pixels=raw,
            frame_hash=digest,
            camera_origin=origin,
        )


class ScriptedImageAgent:
    """A deliberately simple pixel-only policy used to test the interface."""

    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id

    def propose(self, observation: AgentObservation) -> AgentAction:
        frame = observation.frame
        red_pixels = 0
        blue_pixels = 0
        for offset in range(0, len(frame.pixels), 3):
            pixel = tuple(frame.pixels[offset:offset + 3])
            if pixel[0] > pixel[1] * 1.7 and pixel[0] > pixel[2] * 1.7:
                red_pixels += 1
            if pixel[2] > pixel[0] * 1.7 and pixel[2] > pixel[1] * 1.7:
                blue_pixels += 1
        if red_pixels:
            return AgentAction(kind="deposit", color="red")
        if blue_pixels:
            return AgentAction(kind="deposit", color="blue")
        return AgentAction(kind="deposit", color="blue")


def run_camera_feedback_demo(
    *,
    agent_positions: Iterable[Point] = ((3, 3), (4, 3), (5, 3)),
    camera_config: CameraConfig | None = None,
    task_instruction: str = "Coordinate by observing the shared visual field.",
) -> dict[str, object]:
    """Run a deterministic three-agent write -> render -> read -> write chain.

    The return value contains evaluator telemetry. Only AgentObservation is
    passed to ScriptedImageAgent.propose().
    """
    positions = tuple(agent_positions)
    if len(positions) < 2:
        raise ValueError("at least two agents are required")
    field = TraceField(width=12, height=8)
    camera = LocalCamera(camera_config)
    events: list[HarnessEvent] = []
    previous_trace: Trace | None = None
    previous_frame_hash: str | None = None
    agents = [ScriptedImageAgent(f"agent-{i + 1}") for i in range(len(positions))]

    for index, (agent, position) in enumerate(zip(agents, positions)):
        tick = index
        field.advance(tick)
        frame = camera.capture(field, origin=position, tick=tick)
        observation = AgentObservation(
            frame=frame,
            task_instruction=task_instruction,
        )
        events.append(HarnessEvent(
            event_type="camera_exposure",
            tick=tick,
            agent_id=agent.agent_id,
            frame_hash=frame.frame_hash,
            position=position,
        ))
        action = agent.propose(observation)
        if action.kind != "deposit" or action.color not in PALETTE:
            raise RuntimeError("scripted agent emitted an invalid action")
        trace = field.deposit(
            trace_id=f"trace-{index + 1}",
            root_source_id=(
                previous_trace.root_source_id if previous_trace else f"root-{index + 1}"
            ),
            parent_trace_id=previous_trace.trace_id if previous_trace else None,
            position=position,
            color=action.color,
            intensity=1.0,
            tick=tick,
            lifetime=10,
        )
        events.append(HarnessEvent(
            event_type="trace_deposit",
            tick=tick,
            agent_id=agent.agent_id,
            frame_hash=frame.frame_hash,
            trace_id=trace.trace_id,
            root_source_id=trace.root_source_id,
            parent_trace_id=trace.parent_trace_id,
            position=position,
        ))
        previous_trace = trace
        previous_frame_hash = frame.frame_hash

    # Verify a final later-agent view includes the last applied field state.
    final_position = positions[-1]
    final_frame = camera.capture(field, origin=final_position, tick=len(positions))
    events.append(HarnessEvent(
        event_type="post_deposit_camera_frame",
        tick=len(positions),
        agent_id="evaluator",
        frame_hash=final_frame.frame_hash,
        position=final_position,
    ))
    return {
        "version": HARNESS_VERSION,
        "model_calls": 0,
        "randomness_used": False,
        "agent_input_fields": ["rgb_frame", "task_instruction"],
        "events": [event.__dict__.copy() for event in events],
        "trace_count": len(field.evaluator_traces),
        "root_source_count": len({
            trace.root_source_id for trace in field.evaluator_traces
        }),
        "final_frame_hash": final_frame.frame_hash,
        "final_frame_changed_after_deposit": (
            previous_frame_hash is not None
            and final_frame.frame_hash != previous_frame_hash
        ),
    }
