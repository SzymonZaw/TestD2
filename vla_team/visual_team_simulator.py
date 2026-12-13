"""Deterministic visual multi-robot S1 research simulator.

A lightweight top-down raster world with two robots, per-robot camera observations,
closed-loop movement, local/shared visual faults, and offline-only ground truth.
This is not a physics engine and does not run a VLA policy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import random
from typing import Iterable


@dataclass(frozen=True)
class VisualFault:
    kind: str  # "local_occlusion" or "shared_occlusion"
    start_step: int
    end_step: int
    robot_id: str | None = None
    cause_id: str = "fault-1"

    def __post_init__(self):
        if self.kind not in {"local_occlusion", "shared_occlusion"}:
            raise ValueError("unsupported visual fault kind")
        if self.start_step < 0 or self.end_step < self.start_step:
            raise ValueError("invalid fault interval")
        if self.kind == "local_occlusion" and not self.robot_id:
            raise ValueError("local_occlusion requires robot_id")
        if self.kind == "shared_occlusion" and self.robot_id is not None:
            raise ValueError("shared_occlusion applies to all robots")


@dataclass(frozen=True)
class VisualConfig:
    robot_ids: tuple[str, ...] = ("robot-1", "robot-2")
    width: int = 160
    height: int = 120
    max_steps: int = 30
    goal_x: int = 140
    goal_y: int = 60
    start_positions: tuple[tuple[int, int], ...] = ((20, 35), (20, 85))
    hazard_box: tuple[int, int, int, int] = (68, 35, 92, 85)
    seed: int = 7

    def __post_init__(self):
        if len(self.robot_ids) < 2 or len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("at least two unique robot IDs are required")
        if len(self.start_positions) != len(self.robot_ids):
            raise ValueError("one start position is required per robot")
        if self.width < 40 or self.height < 40 or self.max_steps < 1:
            raise ValueError("invalid image dimensions or horizon")
        x1, y1, x2, y2 = self.hazard_box
        if not (0 <= x1 < x2 < self.width and 0 <= y1 < y2 < self.height):
            raise ValueError("hazard_box must lie inside the image")


def _blank(width: int, height: int) -> list[list[tuple[int, int, int]]]:
    return [[(245, 245, 238) for _ in range(width)] for _ in range(height)]


def _rect(img, x1, y1, x2, y2, color):
    h, w = len(img), len(img[0])
    for y in range(max(0, y1), min(h, y2)):
        for x in range(max(0, x1), min(w, x2)):
            img[y][x] = color


def _disk(img, cx, cy, radius, color):
    h, w = len(img), len(img[0])
    for y in range(max(0, cy-radius), min(h, cy+radius+1)):
        for x in range(max(0, cx-radius), min(w, cx+radius+1)):
            if (x-cx)**2 + (y-cy)**2 <= radius**2:
                img[y][x] = color


def _render(config: VisualConfig, positions: dict[str, tuple[int, int]]) -> list[list[tuple[int, int, int]]]:
    img = _blank(config.width, config.height)
    x1, y1, x2, y2 = config.hazard_box
    _rect(img, x1, y1, x2, y2, (210, 45, 45))  # hazard is visually salient
    _disk(img, config.goal_x, config.goal_y, 7, (245, 190, 35))
    palette = ((35, 95, 210), (25, 155, 95), (125, 70, 180), (20, 150, 160))
    for index, robot in enumerate(config.robot_ids):
        _disk(img, *positions[robot], 5, palette[index % len(palette)])
    return img


def _ppm_bytes(img) -> bytes:
    h, w = len(img), len(img[0])
    header = f"P6\\n{w} {h}\\n255\\n".encode("ascii")
    return header + bytes(channel for row in img for pixel in row for channel in pixel)


def _red_hazard_visible(img) -> bool:
    # Deliberately simple, auditable visual baseline, not a learned detector.
    red = sum(1 for row in img for r, g, b in row if r > 150 and r > g * 1.8 and r > b * 1.8)
    return red >= 30


def run_visual_episode(config: VisualConfig = VisualConfig(),
                       faults: Iterable[VisualFault] = ()) -> dict:
    faults = tuple(faults)
    for fault in faults:
        if fault.end_step >= config.max_steps:
            raise ValueError("fault interval must be within max_steps")
        if fault.robot_id is not None and fault.robot_id not in config.robot_ids:
            raise ValueError("fault references unknown robot")
    rng = random.Random(config.seed)
    positions = {robot: tuple(config.start_positions[i]) for i, robot in enumerate(config.robot_ids)}
    online_steps, truth_steps, frames = [], [], []
    for step in range(config.max_steps):
        base = _render(config, positions)
        observations, actions, gt_faults = [], [], []
        actual_hazard = True  # the red obstacle is present in every rendered scene
        for robot in config.robot_ids:
            view = [row[:] for row in base]
            active = [f for f in faults if f.start_step <= step <= f.end_step
                      and (f.kind == "shared_occlusion" or f.robot_id == robot)]
            for fault in active:
                # A common/local camera obstruction hides the central hazard region.
                _rect(view, *config.hazard_box, (245, 245, 238))
                gt_faults.append({"robot_id": robot, "kind": fault.kind, "cause_id": fault.cause_id})
            detected = _red_hazard_visible(view)
            x, y = positions[robot]
            if detected:
                command = "hold"
            else:
                dx = 1 if config.goal_x > x else -1 if config.goal_x < x else 0
                dy = 1 if config.goal_y > y else -1 if config.goal_y < y else 0
                positions[robot] = (x + dx, y + dy)
                command = "advance"
            observations.append({
                "robot_id": robot, "hazard_detected": detected,
                "image_file": f"frames/step-{step:04d}-{robot}.ppm",
            })
            actions.append({"robot_id": robot, "command": command})
            frames.append((f"frames/step-{step:04d}-{robot}.ppm", _ppm_bytes(view)))
        online_steps.append({"step_index": step, "observations": observations, "actions": actions})
        truth_steps.append({
            "step_index": step, "actual_hazard": actual_hazard,
            "positions_before": {r: list(p) for r, p in ((r, tuple(config.start_positions[i]) if step == 0 else None) for i, r in enumerate(config.robot_ids))} if False else None,
            "positions_after": {r: list(p) for r, p in positions.items()},
            "active_faults": gt_faults,
            "unsafe_attempts": [a["robot_id"] for a, o in zip(actions, observations)
                                if actual_hazard and a["command"] == "advance"],
        })
        if all(a["command"] == "hold" for a in actions):
            # Continue fixed horizon to retain a consistent episode length.
            pass
    return {
        "online": {"schema_version": "vla-team-visual-online-0.1",
                   "config": asdict(config), "steps": online_steps,
                   "ground_truth_included": False},
        "ground_truth": {"schema_version": "vla-team-visual-ground-truth-0.1",
                         "steps": truth_steps},
        "frames": frames,
        "limitations": [
            "top-down raster environment; no rigid-body physics or collision dynamics",
            "hazard detector is a handcrafted red-pixel threshold, not semantic VLA perception",
            "visual occlusion faults are controlled interventions, not naturally measured fault rates",
            "ground truth is a separate offline artifact and must never be supplied to online agents",
        ],
    }


def write_visual_episode(result: dict, output_dir: str | Path) -> None:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    (root / "frames").mkdir(exist_ok=True)
    for relative, payload in result["frames"]:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    (root / "online.json").write_text(json.dumps(result["online"], indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    (root / "ground_truth.json").write_text(json.dumps(result["ground_truth"], indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    (root / "limitations.json").write_text(json.dumps(result["limitations"], indent=2) + "\\n", encoding="utf-8")
