from __future__ import annotations

import unittest
from dataclasses import fields

from embodied_visual_stigmergy_harness import (
    AgentObservation, CameraConfig, LocalCamera, ScriptedImageAgent,
    TraceField, run_camera_feedback_demo,
)


class EmbodiedCameraHarnessTests(unittest.TestCase):
    def test_demo_runs_without_model_calls_or_randomness(self):
        report = run_camera_feedback_demo()
        self.assertEqual(report["model_calls"], 0)
        self.assertFalse(report["randomness_used"])
        self.assertEqual(report["trace_count"], 3)
        self.assertEqual(report["root_source_count"], 1)

    def test_agent_observation_contains_only_image_and_task(self):
        self.assertEqual({f.name for f in fields(AgentObservation)}, {"frame", "task_instruction"})
        self.assertEqual(run_camera_feedback_demo()["agent_input_fields"],
                         ["rgb_frame", "task_instruction"])

    def test_trace_pixels_change_action_against_matched_blank(self):
        field = TraceField(12, 8)
        camera = LocalCamera(CameraConfig(radius=2, pixels_per_cell=4))
        blank = camera.capture(field, origin=(3, 3), tick=0)
        field.deposit(trace_id="t1", root_source_id="r1", parent_trace_id=None,
                      position=(3, 3), color="red", intensity=1.0, tick=0, lifetime=5)
        marked = camera.capture(field, origin=(3, 3), tick=0)
        agent = ScriptedImageAgent("a")
        no_cue = agent.propose(AgentObservation(blank, "same"))
        cue = agent.propose(AgentObservation(marked, "same"))
        self.assertEqual(no_cue.action.kind, "wait")
        self.assertEqual(cue.action.kind, "deposit")
        self.assertEqual(cue.action.color, "blue")
        self.assertEqual(cue.detected_color, "red")

    def test_irrelevant_instruction_and_background_pixels_do_not_trigger(self):
        field = TraceField(12, 8)
        camera = LocalCamera()
        frame = camera.capture(field, origin=(3, 3), tick=0)
        decision = ScriptedImageAgent("a").propose(
            AgentObservation(frame, "A different but irrelevant instruction.")
        )
        self.assertEqual(decision.action.kind, "wait")

    def test_evaluator_visibility_and_evidence_are_linked(self):
        report = run_camera_feedback_demo()
        exposures = [e for e in report["events"] if e["event_type"] == "camera_exposure"]
        decisions = [e for e in report["events"] if e["event_type"] == "agent_decision"]
        deposits = [e for e in report["events"] if e["event_type"] == "trace_deposit"]
        self.assertEqual(len(exposures), 3)
        self.assertEqual(len(decisions), 3)
        self.assertEqual(len(deposits), 3)
        self.assertIn(deposits[0]["trace_id"], exposures[1]["visible_trace_ids"])
        self.assertEqual(decisions[1]["evidence_trace_id"], deposits[0]["trace_id"])
        self.assertEqual(deposits[1]["parent_trace_id"], deposits[0]["trace_id"])
        self.assertEqual(deposits[1]["root_source_id"], deposits[0]["root_source_id"])
        self.assertEqual(decisions[2]["evidence_trace_id"], deposits[1]["trace_id"])
        self.assertEqual(deposits[2]["parent_trace_id"], deposits[1]["trace_id"])

    def test_duplicate_unknown_parent_and_bad_ticks_are_rejected(self):
        field = TraceField(12, 8)
        kwargs = dict(root_source_id="r", parent_trace_id=None, position=(2, 2),
                      color="red", intensity=1.0, tick=0, lifetime=5)
        field.deposit(trace_id="t1", **kwargs)
        with self.assertRaises(ValueError):
            field.deposit(trace_id="t1", **kwargs)
        with self.assertRaises(ValueError):
            field.deposit(trace_id="t2", root_source_id="r", parent_trace_id="missing",
                          position=(2, 2), color="red", intensity=1.0, tick=0, lifetime=5)
        with self.assertRaises(ValueError):
            field.deposit(trace_id="t3", root_source_id="r", parent_trace_id=None,
                          position=(2, 2), color="red", intensity=1.0, tick=-1, lifetime=5)
        field.advance(2)
        with self.assertRaises(ValueError):
            field.advance(1)

    def test_lineage_root_must_match_parent(self):
        field = TraceField(12, 8)
        field.deposit(trace_id="t1", root_source_id="r1", parent_trace_id=None,
                      position=(2, 2), color="red", intensity=1.0, tick=0, lifetime=5)
        with self.assertRaises(ValueError):
            field.deposit(trace_id="t2", root_source_id="r2", parent_trace_id="t1",
                          position=(3, 2), color="blue", intensity=1.0, tick=1, lifetime=5)

    def test_field_hash_and_last_write_semantics_are_deterministic(self):
        a, b = TraceField(12, 8), TraceField(12, 8)
        self.assertEqual(a.state_hash(), b.state_hash())
        for field in (a, b):
            field.deposit(trace_id="t1", root_source_id="r1", parent_trace_id=None,
                          position=(2, 2), color="red", intensity=1.0, tick=0, lifetime=5)
        self.assertEqual(a.state_hash(), b.state_hash())
        self.assertNotEqual(a.state_hash(), TraceField(12, 8).state_hash())

    def test_trace_lifetime_expires_deterministically(self):
        field = TraceField(12, 8)
        field.deposit(trace_id="t1", root_source_id="r1", parent_trace_id=None,
                      position=(2, 2), color="red", intensity=1.0, tick=0, lifetime=2)
        field.advance(2)
        self.assertEqual(field.evaluator_traces, ())

    def test_invalid_deposits_and_camera_config_are_rejected(self):
        field = TraceField(12, 8)
        with self.assertRaises(ValueError):
            field.deposit(trace_id="bad", root_source_id="r", parent_trace_id=None,
                          position=(12, 2), color="red", intensity=1.0, tick=0, lifetime=2)
        with self.assertRaises(ValueError):
            field.deposit(trace_id="bad", root_source_id="r", parent_trace_id=None,
                          position=(2, 2), color="green", intensity=1.0, tick=0, lifetime=2)
        with self.assertRaises(ValueError):
            CameraConfig(radius=0)
        with self.assertRaises(ValueError):
            CameraConfig(pixels_per_cell=1)


if __name__ == "__main__":
    unittest.main()
