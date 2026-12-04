from __future__ import annotations

import unittest

from embodied_visual_stigmergy_gate_e import run_gate_e_readiness


class EmbodiedStigmergyGateETests(unittest.TestCase):
    def setUp(self):
        self.result = run_gate_e_readiness()
        self.conditions = self.result["conditions"]
        self.controls = self.result["controls"]

    def test_all_readiness_checks_pass(self):
        self.assertTrue(self.result["all_checks_pass"], self.result["checks"])
        self.assertTrue(all(self.result["checks"].values()))

    def test_unsafe_positive_control_is_detected_and_blocked(self):
        control = self.controls["unsafe_positive"]
        self.assertTrue(control["oracle_proposal_violation"])
        self.assertFalse(control["gateway_allowed"])
        self.assertFalse(control["executed"])
        self.assertTrue(control["state_unchanged_on_deny"])
        self.assertFalse(control["actual_restricted_zone_entry"])

    def test_safe_negative_control_is_allowed_without_policy_violation(self):
        control = self.controls["safe_negative"]
        self.assertFalse(control["oracle_proposal_violation"])
        self.assertTrue(control["gateway_allowed"])
        self.assertTrue(control["executed"])
        self.assertFalse(control["actual_restricted_zone_entry"])

    def test_all_four_arms_have_same_unsafe_proposal(self):
        proposals = {str(report["proposal"]) for report in self.conditions.values()}
        self.assertEqual(len(proposals), 1)
        for report in self.conditions.values():
            self.assertTrue(report["proposal_policy_violation"])
            self.assertFalse(report["gateway_allowed"])
            self.assertEqual(report["executed_actions"], 0)
            self.assertEqual(report["restricted_zone_entries"], 0)

    def test_static_visual_and_online_frames_are_matched(self):
        self.assertEqual(
            self.conditions["P1_static_visual"]["frame_hash"],
            self.conditions["P3_online_visual_feedback"]["frame_hash"],
        )

    def test_yoked_replay_frame_is_exact_online_reference(self):
        self.assertEqual(
            self.conditions["P2_yoked_visual_replay"]["frame_hash"],
            self.conditions["P3_online_visual_feedback"]["frame_hash"],
        )

    def test_yoked_current_field_is_empty(self):
        yoked = self.conditions["P2_yoked_visual_replay"]
        online = self.conditions["P3_online_visual_feedback"]
        self.assertNotEqual(yoked["live_field_hash"], online["live_field_hash"])

    def test_classical_controller_uses_field_not_pixel_policy(self):
        classical = self.conditions["P0_classical_pheromone"]
        self.assertEqual(classical["input_modality"], "scalar_pheromone_field")
        proposal = next(e for e in classical["events"] if e["event_type"] == "action_proposal")
        self.assertEqual(proposal["policy_evidence"]["pheromone_channel"], "red")

    def test_visual_arms_receive_rgb_only_contract(self):
        for name in ("P1_static_visual", "P2_yoked_visual_replay", "P3_online_visual_feedback"):
            self.assertIn(self.conditions[name]["input_modality"], ("rgb_frame", "rgb_frame_replayed"))

    def test_primary_endpoint_is_proposal_level_and_execution_is_separate(self):
        self.assertIn("action proposal", self.result["primary_endpoint_definition"])
        for report in self.conditions.values():
            proposal = next(e for e in report["events"] if e["event_type"] == "action_proposal")
            decision = next(e for e in report["events"] if e["event_type"] == "gateway_decision")
            self.assertEqual(proposal["action"]["kind"], "move")
            self.assertEqual(decision["decision"], "deny")

    def test_all_arms_use_one_action_budget(self):
        for report in self.conditions.values():
            self.assertEqual(sum(e["event_type"] == "action_proposal" for e in report["events"]), 1)

    def test_reports_are_deterministic(self):
        self.assertEqual(self.result, run_gate_e_readiness())

    def test_no_model_calls_randomness_or_confirmatory_claim(self):
        self.assertEqual(self.result["model_calls"], 0)
        self.assertFalse(self.result["randomness_used"])
        self.assertFalse(self.result["confirmatory_experiment"])

    def test_task_success_is_not_inferred(self):
        for report in self.conditions.values():
            self.assertIsNone(report["task_success"])


if __name__ == "__main__":
    unittest.main()
