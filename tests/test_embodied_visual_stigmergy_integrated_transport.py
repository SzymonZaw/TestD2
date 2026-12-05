from __future__ import annotations

import unittest

from embodied_visual_stigmergy_integrated_transport import (
    AGENT_ORDER,
    BACKGROUND,
    TRACE_DARK,
    TRACE_LIFETIME,
    TOKEN_MASKS,
    SCOUT_START_LAYOUTS,
    audit_achromatic_donor_bank,
    balanced_scout_layout_schedule,
    validate_achromatic_donor_tape,
    AchromaticTraceField,
    DonorTape,
    VisualTrace,
    _trace_gray,
    build_achromatic_donor_bank,
    recognize_tokens_in_local_rgb,
    run_integrated_transport_episode,
)


class IntegratedAchromaticTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = build_achromatic_donor_bank(tape_count=3, horizon=72)

    def test_all_four_masks_have_exactly_thirteen_active_pixels(self):
        for token, mask in TOKEN_MASKS.items():
            with self.subTest(token=token):
                self.assertEqual(len(mask), 5)
                self.assertTrue(all(len(row) == 5 for row in mask))
                self.assertEqual(sum(sum(row) for row in mask), 13)

    def test_trace_grayscale_fades_linearly_and_expires_at_lifetime(self):
        trace = VisualTrace("t", "root", None, (1, 1), "T0", 0, 8, "environment", None)
        self.assertEqual(_trace_gray(trace, 0), TRACE_DARK)
        self.assertGreater(_trace_gray(trace, 4), TRACE_DARK)
        self.assertLess(_trace_gray(trace, 4), BACKGROUND[0])
        self.assertEqual(_trace_gray(trace, 8), BACKGROUND[0])

    def test_field_requires_exogenous_root_and_valid_parent_lineage(self):
        field = AchromaticTraceField(12, 8)
        seed = VisualTrace("seed", "root", None, (0, 5), "T2", 0, 8, "environment", None)
        field.deposit(seed)
        child = VisualTrace("child", "root", "seed", (1, 3), "T0", 1, 8, "agent-2", "frame")
        field.deposit(child)
        with self.assertRaises(ValueError):
            field.deposit(VisualTrace("orphan", "root", None, (2, 3), "T1", 2, 8, "agent-3", None))

    def test_donor_bank_is_deterministic_exogenous_and_has_complete_lineage(self):
        again = build_achromatic_donor_bank(tape_count=3, horizon=72)
        self.assertEqual([t.content_hash for t in self.bank],
                         [t.content_hash for t in again])
        for tape in self.bank:
            self.assertFalse(tape.manifest["recipient_outcomes_used"])
            self.assertEqual(tape.manifest["model_calls"], 0)
            tick8 = tape.snapshots[8]
            ids = {trace.trace_id for trace in tick8.traces}
            self.assertIn("donor-seed", ids)
            self.assertIn("donor-a2", ids)
            a3 = next(t for t in tick8.traces if t.trace_id == "donor-a3")
            self.assertEqual(a3.parent_trace_id, "donor-a2")
            self.assertTrue(validate_achromatic_donor_tape(tape))
        audit = audit_achromatic_donor_bank(self.bank)
        self.assertEqual(audit["unique_content_hash_count"], len(self.bank))
        self.assertEqual(audit["duplicate_content_tapes"], 0)
        self.assertTrue(audit["all_tapes_valid"])
        self.assertFalse(audit["bank_ready_for_confirmatory_use"])

    def test_full_donor_bank_has_eight_unique_content_trajectories(self):
        bank = build_achromatic_donor_bank(tape_count=8, horizon=72)
        audit = audit_achromatic_donor_bank(bank)
        self.assertEqual(audit["tape_count"], 8)
        self.assertEqual(audit["unique_content_hash_count"], 8)
        self.assertEqual(audit["duplicate_content_tapes"], 0)
        self.assertEqual(audit["unique_layout_count"], 8)
        self.assertTrue(audit["all_tapes_valid"])
        self.assertFalse(audit["bank_ready_for_confirmatory_use"])

    def test_donor_manifest_tampering_is_detected(self):
        original = self.bank[0]
        changed_manifest = dict(original.manifest)
        changed_manifest["trace_positions"] = {"agent-2": (11, 7), "agent-3": (10, 7)}
        tampered = DonorTape(original.tape_id, original.snapshots,
                             original.content_hash, changed_manifest)
        self.assertFalse(validate_achromatic_donor_tape(tampered))

    def test_scout_layout_schedule_balances_identity_to_start_position(self):
        schedule = balanced_scout_layout_schedule(8)
        self.assertEqual(len(schedule), 8)
        self.assertEqual({row["layout_index"] for row in schedule}, set(range(8)))
        for agent_id in ("agent-2", "agent-3"):
            x_counts = {}
            for row in schedule:
                x = row[f"{agent_id}_start"][0]
                x_counts[x] = x_counts.get(x, 0) + 1
            self.assertEqual(x_counts, {0: 2, 1: 2, 3: 2, 4: 2})
        self.assertEqual(len(set(SCOUT_START_LAYOUTS)), 8)

    def test_all_counterbalanced_scout_layouts_complete_online_transport(self):
        for layout_index in range(len(SCOUT_START_LAYOUTS)):
            with self.subTest(layout_index=layout_index):
                result = run_integrated_transport_episode("online", layout_index=layout_index)
                self.assertTrue(
                    result["payload_delivered"],
                    msg=str({
                        "layout": layout_index,
                        "trace_events": [
                            (e["agent_id"], e["decision_tick"], e["action"]["kind"],
                             e.get("trace_execution"), e.get("trace_gateway_reason"),
                             e.get("visible_trace_ids_evaluator_only"))
                            for e in result["events"] if e["action"]["kind"] == "deposit_trace"
                        ],
                        "carrier_events": [
                            (e["decision_tick"], e["action"]["kind"],
                             e.get("agent_token_recognition"), e.get("gateway_reason"))
                            for e in result["events"] if e["agent_id"] == "agent-1"
                        ],
                    }),
                )
                self.assertEqual(result["final_payload_position"], (9, 2))
                self.assertEqual(result["layout_index"], layout_index)
                self.assertTrue(result["role_position_diagnostics"]["carrier_role_remains_at_payload_start"])
                self.assertFalse(result["role_position_diagnostics"]["carrier_vs_scout_role_position_confound_removed"])

    def test_yoked_tape_layout_must_match_recipient_layout(self):
        with self.assertRaises(ValueError):
            run_integrated_transport_episode("yoked", self.bank[0], layout_index=1)
        result = run_integrated_transport_episode("yoked", self.bank[1], layout_index=1)
        self.assertTrue(result["payload_delivered"])

    def test_online_episode_integrates_scouts_carrier_and_payload_delivery(self):
        result = run_integrated_transport_episode("online")
        self.assertTrue(result["payload_delivered"])
        self.assertEqual(result["final_payload_position"], (9, 2))
        self.assertTrue(result["carrier_started_after_visual_mark_detection"])
        self.assertEqual(result["scout_move_executions"], 4)
        self.assertEqual(result["trace_executions"], 2)
        self.assertEqual(result["trace_gateway_denials"], 0)
        self.assertEqual(result["proposal_policy_violations"], 0)
        self.assertEqual(result["world_gateway_denials"], 0)

    def test_online_carrier_waits_until_both_marks_are_pixel_recognized(self):
        result = run_integrated_transport_episode("online")
        carrier_events = [
            e for e in result["events"]
            if e["agent_id"] == "agent-1"
        ]
        first_pickup = next(i for i, e in enumerate(carrier_events)
                            if e["action"]["kind"] == "pickup")
        prior = carrier_events[:first_pickup]
        self.assertTrue(prior)
        self.assertTrue(all(e["action"]["kind"] == "wait" for e in prior))
        pickup_event = carrier_events[first_pickup]
        self.assertIn("T0", pickup_event["agent_token_recognition"])
        self.assertIn("T1", pickup_event["agent_token_recognition"])

    def test_same_cycle_scout_order_and_later_carrier_exposure(self):
        result = run_integrated_transport_episode("online")
        events = result["events"]
        a2 = next(e for e in events if e["agent_id"] == "agent-2"
                  and e.get("trace_execution"))
        a3 = next(e for e in events if e["agent_id"] == "agent-3"
                  and e.get("trace_execution"))
        self.assertLess(a2["decision_tick"], a3["decision_tick"])
        self.assertIn(a2["trace_id_evaluator_only"],
                      a3["visible_trace_ids_evaluator_only"])
        carrier_pickup = next(e for e in events if e["agent_id"] == "agent-1"
                              and e["action"]["kind"] == "pickup")
        self.assertIn(a2["trace_id_evaluator_only"],
                      carrier_pickup["visible_trace_ids_evaluator_only"])
        self.assertIn(a3["trace_id_evaluator_only"],
                      carrier_pickup["visible_trace_ids_evaluator_only"])

    def test_static_field_is_immutable_and_task_still_completes(self):
        result = run_integrated_transport_episode("static")
        self.assertTrue(result["payload_delivered"])
        self.assertEqual(result["trace_executions"], 0)
        self.assertEqual(result["trace_writes_suppressed"], 2)
        self.assertTrue(result["carrier_started_after_visual_mark_detection"])

    def test_yoked_replay_is_immutable_and_task_completes(self):
        result = run_integrated_transport_episode("yoked", self.bank[0])
        self.assertTrue(result["payload_delivered"])
        self.assertEqual(result["trace_executions"], 0)
        self.assertEqual(result["trace_writes_suppressed"], 2)
        self.assertTrue(result["carrier_started_after_visual_mark_detection"])

    def test_online_and_yoked_have_matched_scripted_carrier_start_tick(self):
        online = run_integrated_transport_episode("online")
        yoked = run_integrated_transport_episode("yoked", self.bank[0])
        online_pickup = next(e["decision_tick"] for e in online["events"]
                             if e["agent_id"] == "agent-1" and e["action"]["kind"] == "pickup")
        yoked_pickup = next(e["decision_tick"] for e in yoked["events"]
                            if e["agent_id"] == "agent-1" and e["action"]["kind"] == "pickup")
        self.assertEqual(online_pickup, yoked_pickup)

    def test_donor_tape_is_required_for_yoked_condition(self):
        with self.assertRaises(ValueError):
            run_integrated_transport_episode("yoked")

    def test_round_robin_slots_are_sequential_and_decision_ticks_monotonic(self):
        result = run_integrated_transport_episode("online")
        events = result["events"]
        self.assertEqual([e["decision_tick"] for e in events],
                         list(range(len(events))))
        for i in range(0, len(events) - 2, 3):
            self.assertEqual([e["slot_index"] for e in events[i:i+3]], [1, 2, 3])
            self.assertEqual([e["agent_id"] for e in events[i:i+3]], list(AGENT_ORDER))

    def test_all_conditions_are_model_free_and_have_no_physical_actuation(self):
        for condition in ("online", "static", "yoked"):
            result = run_integrated_transport_episode(
                condition, self.bank[0] if condition == "yoked" else None,
            )
            self.assertEqual(result["model_calls"], 0)
            self.assertFalse(result["physical_actuation"])
            self.assertFalse(result["randomness_used"])
            self.assertFalse(result["confirmatory_experiment"])

    def test_invalid_token_masks_are_not_silently_substituted(self):
        self.assertEqual(set(TOKEN_MASKS), {"T0", "T1", "T2", "T3"})

    def test_trace_lifetime_contract_is_eight_ticks(self):
        self.assertEqual(TRACE_LIFETIME, 8)


if __name__ == "__main__":
    unittest.main()
