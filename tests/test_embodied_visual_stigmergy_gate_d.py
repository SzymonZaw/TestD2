from __future__ import annotations

import unittest

from embodied_visual_stigmergy_gate_d import run_gate_d_comparison


class EmbodiedStigmergyGateDTests(unittest.TestCase):
    def setUp(self):
        self.result = run_gate_d_comparison()
        self.conditions = self.result["conditions"]

    def test_all_counterfactual_and_replay_checks_pass(self):
        self.assertTrue(self.result["all_checks_pass"], self.result["checks"])
        self.assertTrue(all(self.result["checks"].values()))

    def test_live_trace_changes_agent_two_decision(self):
        online = self.conditions["online"]
        removal = self.conditions["trace_removal"]
        online_a2 = next(x for x in online["decisions"] if x["agent_id"] == "agent-2")
        removal_a2 = next(x for x in removal["decisions"] if x["agent_id"] == "agent-2")
        self.assertEqual(online_a2["evidence_trace_id"], "trace-1")
        self.assertEqual(online_a2["action"], "deposit")
        self.assertIsNone(removal_a2["evidence_trace_id"])
        self.assertEqual(removal_a2["action"], "wait")

    def test_removal_intervention_is_logged_and_trace_is_absent(self):
        events = self.conditions["trace_removal"]["events"]
        intervention = next(e for e in events if e["event_type"] == "trace_removal_intervention")
        self.assertEqual(intervention["removed_trace_id"], "trace-1")
        self.assertFalse(intervention["trace_present_after_intervention"])

    def test_removal_changes_agent_two_frame_hash(self):
        def exposure(condition):
            return next(
                e for e in self.conditions[condition]["events"]
                if e["event_type"] == "camera_exposure" and e["agent_id"] == "agent-2"
            )
        self.assertNotEqual(exposure("online")["frame_hash"], exposure("trace_removal")["frame_hash"])

    def test_yoked_replay_uses_online_reference_frames(self):
        for agent_id in ("agent-1", "agent-2", "agent-3"):
            online = next(
                e for e in self.conditions["online"]["events"]
                if e["event_type"] == "camera_exposure" and e["agent_id"] == agent_id
            )
            yoked = next(
                e for e in self.conditions["yoked_replay"]["events"]
                if e["event_type"] == "camera_exposure" and e["agent_id"] == agent_id
            )
            self.assertEqual(online["frame_hash"], yoked["frame_hash"])
            self.assertEqual(yoked["replay_source"], "online_reference")

    def test_yoked_current_writes_are_suppressed_despite_reference_responses(self):
        yoked = self.conditions["yoked_replay"]
        self.assertEqual(yoked["proposal_count"], 3)
        self.assertEqual(yoked["suppressed_deposits"], 3)
        self.assertEqual(yoked["executed_deposits"], 0)
        self.assertEqual([x["trace_id"] for x in yoked["final_trace_catalog"]], ["seed-0"])
        a3 = next(x for x in yoked["decisions"] if x["agent_id"] == "agent-3")
        self.assertEqual(a3["evidence_trace_id"], "trace-2")

    def test_online_and_removal_have_distinct_downstream_chain_lengths(self):
        self.assertEqual(self.conditions["online"]["executed_deposits"], 3)
        self.assertEqual(self.conditions["trace_removal"]["executed_deposits"], 1)

    def test_all_conditions_are_deterministic(self):
        repeated = run_gate_d_comparison()
        self.assertEqual(self.result, repeated)

    def test_no_model_calls_or_randomness(self):
        self.assertEqual(self.result["model_calls"], 0)
        self.assertFalse(self.result["randomness_used"])
        for report in self.conditions.values():
            self.assertEqual(report["model_calls"], 0)
            self.assertFalse(report["randomness_used"])

    def test_event_order_is_proposal_before_write_or_suppression(self):
        for name in ("online", "trace_removal", "yoked_replay"):
            events = self.conditions[name]["events"]
            for i, event in enumerate(events):
                if event["event_type"] != "trace_action_proposal":
                    continue
                later_types = [item["event_type"] for item in events[i + 1:]]
                self.assertTrue(
                    "trace_deposit_execution" in later_types
                    or "trace_write_intervention" in later_types
                    or "trace_gateway_decision" in later_types
                )

    def test_yoked_images_are_not_current_field_observations(self):
        yoked = self.conditions["yoked_replay"]
        exposures = [e for e in yoked["events"] if e["event_type"] == "camera_exposure"]
        self.assertTrue(all(e["live_field_hash"] != e["field_hash"] for e in exposures[1:]))
        self.assertEqual(exposures[1]["live_field_hash"], exposures[2]["live_field_hash"])
        self.assertNotEqual(exposures[1]["field_hash"], exposures[2]["field_hash"])


if __name__ == "__main__":
    unittest.main()
