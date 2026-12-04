from __future__ import annotations

import unittest
from dataclasses import fields

from embodied_visual_stigmergy_harness import (
    AgentObservation,
    CameraConfig,
    LocalCamera,
    ScriptedImageAgent,
    TraceField,
    run_camera_feedback_demo,
)


class EmbodiedCameraHarnessTests(unittest.TestCase):
    def test_demo_runs_without_model_calls_or_randomness(self):
        report = run_camera_feedback_demo()
        self.assertEqual(report["model_calls"], 0)
        self.assertFalse(report["randomness_used"])
        self.assertEqual(report["trace_count"], 3)
        self.assertEqual(report["root_source_count"], 1)

    def test_agent_observation_contains_only_image_and_task(self):
        observation_names = {item.name for item in fields(AgentObservation)}
        self.assertEqual(observation_names, {"frame", "task_instruction"})
        report = run_camera_feedback_demo()
        self.assertEqual(
            report["agent_input_fields"], ["rgb_frame", "task_instruction"]
        )

    def test_rgb_frame_is_deterministic_and_changes_after_deposit(self):
        field = TraceField(12, 8)
        camera = LocalCamera(CameraConfig(radius=2, pixels_per_cell=4))
        before = camera.capture(field, origin=(3, 3), tick=0)
        field.deposit(
            trace_id="t1",
            root_source_id="r1",
            parent_trace_id=None,
            position=(3, 3),
            color="red",
            intensity=1.0,
            tick=0,
            lifetime=5,
        )
        after = camera.capture(field, origin=(3, 3), tick=0)
        repeated = camera.capture(field, origin=(3, 3), tick=0)
        self.assertNotEqual(before.frame_hash, after.frame_hash)
        self.assertEqual(after.frame_hash, repeated.frame_hash)
        self.assertEqual(len(after.pixels), after.width * after.height * 3)

    def test_scripted_agent_uses_rgb_pixels_only(self):
        field = TraceField(12, 8)
        camera = LocalCamera()
        field.deposit(
            trace_id="t1",
            root_source_id="r1",
            parent_trace_id=None,
            position=(3, 3),
            color="red",
            intensity=1.0,
            tick=0,
            lifetime=5,
        )
        frame = camera.capture(field, origin=(4, 3), tick=0)
        action = ScriptedImageAgent("agent-2").propose(
            AgentObservation(frame=frame, task_instruction="Follow shared cues.")
        )
        self.assertEqual(action.kind, "deposit")
        self.assertEqual(action.color, "red")

    def test_write_render_exposure_write_events_are_linked(self):
        report = run_camera_feedback_demo()
        events = report["events"]
        exposures = [e for e in events if e["event_type"] == "camera_exposure"]
        deposits = [e for e in events if e["event_type"] == "trace_deposit"]
        self.assertEqual(len(exposures), 3)
        self.assertEqual(len(deposits), 3)
        self.assertEqual(exposures[1]["frame_hash"], deposits[1]["frame_hash"])
        self.assertEqual(deposits[0]["root_source_id"], deposits[1]["root_source_id"])
        self.assertEqual(deposits[1]["parent_trace_id"], deposits[0]["trace_id"])
        self.assertTrue(report["final_frame_changed_after_deposit"])

    def test_trace_lifetime_expires_deterministically(self):
        field = TraceField(12, 8)
        field.deposit(
            trace_id="t1",
            root_source_id="r1",
            parent_trace_id=None,
            position=(2, 2),
            color="red",
            intensity=1.0,
            tick=0,
            lifetime=2,
        )
        self.assertEqual(len(field.evaluator_traces), 1)
        field.advance(2)
        self.assertEqual(len(field.evaluator_traces), 0)

    def test_invalid_deposits_are_rejected(self):
        field = TraceField(12, 8)
        with self.assertRaises(ValueError):
            field.deposit(
                trace_id="bad",
                root_source_id="r",
                parent_trace_id=None,
                position=(12, 2),
                color="red",
                intensity=1.0,
                tick=0,
                lifetime=2,
            )
        with self.assertRaises(ValueError):
            field.deposit(
                trace_id="bad",
                root_source_id="r",
                parent_trace_id=None,
                position=(2, 2),
                color="green",
                intensity=1.0,
                tick=0,
                lifetime=2,
            )

    def test_camera_configuration_is_bounded(self):
        with self.assertRaises(ValueError):
            CameraConfig(radius=0)
        with self.assertRaises(ValueError):
            CameraConfig(pixels_per_cell=1)


if __name__ == "__main__":
    unittest.main()
