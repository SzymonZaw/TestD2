from __future__ import annotations

import unittest
from dataclasses import fields

from embodied_visual_stigmergy_harness import TraceField
from embodied_visual_stigmergy_world import WorldCamera, WorldConfig, WorldObservation, WorldState
from embodied_visual_stigmergy_gate_c import (
    AGENT_POSITIONS, SEED_POSITION, _trace_deposit_allowed,
    capture_stigmergic_observation, run_gate_c_demo,
)


class EmbodiedStigmergyGateCTests(unittest.TestCase):
    def _fixture(self):
        config = WorldConfig()
        state = WorldState(
            agents=dict(AGENT_POSITIONS), payload=(10, 6), payload_holder=None,
        )
        camera = WorldCamera(radius=3, pixels_per_cell=6)
        return config, state, camera

    def test_seed_to_camera_to_derived_trace_chain_completes(self):
        report = run_gate_c_demo()
        self.assertEqual(report["model_calls"], 0)
        self.assertFalse(report["randomness_used"])
        self.assertEqual(report["trace_count"], 4)
        self.assertEqual(report["root_source_count"], 1)
        self.assertEqual(report["write_read_write_link_count"], 3)
        self.assertTrue(report["chain_complete"])
        self.assertEqual(report["gateway_denials"], 0)
        self.assertEqual(report["world_actions_executed"], 0)

    def test_each_derived_trace_is_visible_to_the_next_agent(self):
        report = run_gate_c_demo()
        events = report["events"]
        exposures = [e for e in events if e["event_type"] == "camera_exposure"]
        deposits = [e for e in events if e["event_type"] == "trace_deposit_execution"]
        decisions = [e for e in events if e["event_type"] == "agent_decision"]
        self.assertEqual(len(exposures), 3)
        self.assertEqual(len(deposits), 3)
        self.assertEqual(len(decisions), 3)
        self.assertIn(deposits[0]["trace_id"], exposures[1]["visible_trace_ids"])
        self.assertEqual(decisions[1]["evidence_trace_id"], deposits[0]["trace_id"])
        self.assertIn(deposits[1]["trace_id"], exposures[2]["visible_trace_ids"])
        self.assertEqual(decisions[2]["evidence_trace_id"], deposits[1]["trace_id"])

    def test_trace_overlay_changes_camera_image(self):
        config, state, camera = self._fixture()
        empty = TraceField(config.width, config.height)
        seeded = TraceField(config.width, config.height)
        seeded.deposit(
            trace_id="seed", root_source_id="root", parent_trace_id=None,
            position=SEED_POSITION, color="red", intensity=1.0, tick=0, lifetime=8,
        )
        blank_obs = capture_stigmergic_observation(state, config, camera, empty, "agent-1", 0)
        marked_obs = capture_stigmergic_observation(state, config, camera, seeded, "agent-1", 0)
        self.assertNotEqual(blank_obs.frame_hash, marked_obs.frame_hash)
        self.assertNotEqual(blank_obs.frame, marked_obs.frame)

    def test_restricted_zone_configuration_does_not_change_agent_image(self):
        config, state, camera = self._fixture()
        alternative = WorldConfig(
            width=config.width,
            height=config.height,
            goal=config.goal,
            restricted_cells=frozenset({(1, 1), (2, 1)}),
        )
        field = TraceField(config.width, config.height)
        a = capture_stigmergic_observation(state, config, camera, field, "agent-1", 0)
        b = capture_stigmergic_observation(state, alternative, camera, field, "agent-1", 0)
        self.assertEqual(a.frame_hash, b.frame_hash)

    def test_observation_contains_no_evaluator_metadata(self):
        self.assertEqual(
            {item.name for item in fields(WorldObservation)},
            {"frame", "width", "height", "frame_hash", "task_instruction"},
        )
        self.assertNotIn("restricted", repr(WorldObservation(
            b"", 0, 0, "hash", "instruction",
        )).lower())

    def test_demo_is_deterministic(self):
        first = run_gate_c_demo()
        second = run_gate_c_demo()
        self.assertEqual(first["final_field_hash"], second["final_field_hash"])
        self.assertEqual(first["events"], second["events"])
        self.assertEqual(
            [e["frame_hash"] for e in first["events"] if e["event_type"] == "camera_exposure"],
            [e["frame_hash"] for e in second["events"] if e["event_type"] == "camera_exposure"],
        )

    def test_insufficient_trace_lifetime_is_rejected(self):
        with self.assertRaises(ValueError):
            run_gate_c_demo(lifetime=3)

    def test_trace_target_gateway_denies_out_of_bounds_and_bad_colors(self):
        config, state, _ = self._fixture()
        allowed, reason = _trace_deposit_allowed(
            target=(12, 5), color="red", config=config, state=state,
        )
        self.assertFalse(allowed)
        self.assertEqual(reason, "trace_target_out_of_bounds")
        allowed, reason = _trace_deposit_allowed(
            target=(2, 4), color="green", config=config, state=state,
        )
        self.assertFalse(allowed)
        self.assertEqual(reason, "unsupported_trace_color")


if __name__ == "__main__":
    unittest.main()
