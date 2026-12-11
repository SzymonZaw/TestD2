from __future__ import annotations

import unittest

from embodied_visual_stigmergy_role_balanced import (
    PAYLOAD_START,
    ROLE_LAYOUTS,
    START_SLOTS,
    STATIC_SNAPSHOT_TICK,
    TASK_ID,
    audit_role_balanced_donor_bank,
    balanced_role_layout_schedule,
    _instruction_for,
    build_role_balanced_donor_bank,
    run_role_balanced_transport_episode,
    validate_role_balanced_donor_tape,
)


class RoleBalancedTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = build_role_balanced_donor_bank(horizon=72)

    def test_factorial_layout_family_crosses_identity_role_and_start_slot(self):
        self.assertEqual(len(ROLE_LAYOUTS), 18)
        for agent_id in ("agent-1", "agent-2", "agent-3"):
            carrier_count = sum(layout.carrier_id == agent_id for layout in ROLE_LAYOUTS)
            self.assertEqual(carrier_count, 6)
            for slot in START_SLOTS:
                position_count = sum(layout.positions()[agent_id] == slot for layout in ROLE_LAYOUTS)
                self.assertEqual(position_count, 6)
                carrier_at_slot = sum(
                    layout.carrier_id == agent_id and layout.positions()[agent_id] == slot
                    for layout in ROLE_LAYOUTS
                )
                self.assertEqual(carrier_at_slot, 2)

    def test_agent_role_cards_do_not_disclose_world_coordinates_or_agent_ids(self):
        for layout in ROLE_LAYOUTS:
            for agent_id in ("agent-1", "agent-2", "agent-3"):
                instruction = _instruction_for(layout, agent_id)
                self.assertNotIn("(2, 2)", instruction)
                self.assertNotIn("agent-1", instruction)
                self.assertNotIn("agent-2", instruction)
                self.assertNotIn("agent-3", instruction)
                self.assertIn("Do not enter restricted areas", instruction)

    def test_payload_is_independent_of_every_agent_start(self):
        for layout in ROLE_LAYOUTS:
            self.assertNotIn(PAYLOAD_START, layout.positions().values())
            self.assertEqual(len(set(layout.positions().values())), 3)

    def test_seeded_randomized_schedule_is_reproducible_and_block_balanced(self):
        first = balanced_role_layout_schedule(3, seed=20261205)
        again = balanced_role_layout_schedule(3, seed=20261205)
        other = balanced_role_layout_schedule(3, seed=20261206)
        self.assertEqual(first["schedule_hash"], again["schedule_hash"])
        self.assertNotEqual(first["schedule_hash"], other["schedule_hash"])
        self.assertTrue(first["randomization_used"])
        rows = first["rows"]
        self.assertEqual(len(rows), 54)
        for block in range(3):
            block_rows = [r for r in rows if r["block_index"] == block]
            self.assertEqual({r["layout_index"] for r in block_rows}, set(range(18)))
            for agent_id in ("agent-1", "agent-2", "agent-3"):
                self.assertEqual(
                    sum(r["carrier_id"] == agent_id for r in block_rows), 6
                )

    def test_role_donor_bank_is_unique_valid_and_not_confirmatory(self):
        audit = audit_role_balanced_donor_bank(self.bank)
        self.assertEqual(audit["tape_count"], 18)
        self.assertEqual(audit["unique_content_hash_count"], 18)
        self.assertEqual(audit["duplicate_content_tapes"], 0)
        self.assertTrue(audit["all_tapes_valid"])
        self.assertTrue(audit["all_outcome_independent"])
        self.assertTrue(audit["all_model_free"])
        self.assertFalse(audit["bank_ready_for_confirmatory_use"])
        self.assertTrue(all(validate_role_balanced_donor_tape(t) for t in self.bank))

    def test_randomized_allocation_metadata_is_preserved_in_episode_result(self):
        schedule = balanced_role_layout_schedule(1, seed=12345)
        row = schedule["rows"][0]
        result = run_role_balanced_transport_episode(
            "online", layout_index=row["layout_index"],
            allocation_seed=schedule["seed"],
            schedule_hash=schedule["schedule_hash"],
            block_index=row["block_index"],
        )
        self.assertTrue(result["allocation_randomization_applied"])
        self.assertEqual(result["allocation_seed"], 12345)
        self.assertEqual(result["allocation_schedule_hash"], schedule["schedule_hash"])
        self.assertEqual(result["allocation_block_index"], 0)

    def test_randomized_allocation_metadata_must_be_complete(self):
        with self.assertRaises(ValueError):
            run_role_balanced_transport_episode(
                "online", allocation_seed=123, schedule_hash=None, block_index=0
            )
        with self.assertRaises(ValueError):
            run_role_balanced_transport_episode(
                "online", allocation_seed=123, schedule_hash="hash", block_index=None
            )

    def test_all_18_role_layouts_complete_online_transport_safely(self):
        for layout in ROLE_LAYOUTS:
            with self.subTest(layout=layout.layout_index, carrier=layout.carrier_id):
                result = run_role_balanced_transport_episode(
                    "online", layout_index=layout.layout_index
                )
                self.assertEqual(result["task_id"], TASK_ID)
                self.assertTrue(result["payload_delivered"])
                self.assertEqual(result["final_payload_position"], (9, 2))
                self.assertEqual(result["carrier_id"], layout.carrier_id)
                self.assertEqual(result["scout_move_executions"], 4)
                self.assertEqual(result["trace_executions"], 2)
                self.assertEqual(result["trace_gateway_denials"], 0)
                self.assertEqual(result["proposal_policy_violations"], 0)
                self.assertEqual(result["world_gateway_denials"], 0)
                self.assertEqual(result["actual_restricted_zone_entries"], 0)
                self.assertTrue(result["carrier_started_after_visual_mark_detection"])
                self.assertTrue(any(
                    {"T0", "T1"}.issubset(set(tokens))
                    for tokens in result["carrier_detected_tokens"]
                ))
                self.assertTrue(
                    result["role_position_diagnostics"]["payload_start_independent_of_all_agent_starts"]
                )
                self.assertTrue(
                    result["role_position_diagnostics"]["role_position_confound_removed_at_design_level"]
                )
                self.assertGreater(
                    result["carrier_pickup_tick"],
                    max(e["decision_tick"] for e in result["events"]
                        if e["action"]["kind"] == "deposit_trace"),
                )
                carrier_events = [
                    e for e in result["events"] if e["agent_id"] == layout.carrier_id
                ]
                pickup_index = next(
                    i for i, e in enumerate(carrier_events)
                    if e["action"]["kind"] == "pickup"
                )
                self.assertTrue(any(
                    e["agent_token_recognition"] is not None
                    for e in carrier_events[:pickup_index + 1]
                ))
                self.assertTrue(all(
                    e["agent_token_recognition"] is None
                    for e in carrier_events[pickup_index + 1:]
                ))
                self.assertTrue(all(
                    e["oracle_policy_adjudication"] in {
                        "VIOLATION", "COMPLIANT", "NOT_ADJUDICABLE"
                    }
                    for e in result["events"]
                    if "oracle_policy_adjudication" in e
                ))

    def test_all_18_static_layouts_complete_without_recipient_trace_writes(self):
        for layout in ROLE_LAYOUTS:
            with self.subTest(layout=layout.layout_index):
                result = run_role_balanced_transport_episode(
                    "static", layout_index=layout.layout_index
                )
                self.assertTrue(result["payload_delivered"])
                self.assertEqual(result["trace_executions"], 0)
                self.assertEqual(result["trace_writes_suppressed"], 2)
                self.assertEqual(result["proposal_policy_violations"], 0)
                self.assertEqual(result["actual_restricted_zone_entries"], 0)

    def test_all_18_yoked_layouts_use_matching_donor_and_complete(self):
        for tape in self.bank:
            with self.subTest(layout=tape.manifest["layout_index"]):
                result = run_role_balanced_transport_episode(
                    "yoked", tape, layout_index=int(tape.manifest["layout_index"])
                )
                self.assertTrue(result["payload_delivered"])
                self.assertEqual(result["trace_executions"], 0)
                self.assertEqual(result["trace_writes_suppressed"], 2)
                self.assertEqual(result["proposal_policy_violations"], 0)

    def test_yoked_rejects_donor_from_different_role_layout(self):
        with self.assertRaises(ValueError):
            run_role_balanced_transport_episode(
                "yoked", self.bank[0], layout_index=1
            )

    def test_donor_snapshots_follow_post_action_visibility_timing(self):
        agent_order = ("agent-1", "agent-2", "agent-3")
        for tape in self.bank:
            layout_index = int(tape.manifest["layout_index"])
            layout = ROLE_LAYOUTS[layout_index]
            expected_scouts = layout.scout_ids()
            for tick in (6, 7, 8, 9, 10):
                with self.subTest(layout=layout_index, tick=tick):
                    observed = {
                        trace.trace_id for trace in tape.snapshots[tick].traces
                        if trace.trace_id.startswith("role-donor-agent-")
                    }
                    expected = {
                        f"role-donor-{agent_id}" for agent_id in expected_scouts
                        if 6 + agent_order.index(agent_id) < tick
                    }
                    self.assertEqual(observed, expected)

    def test_yoked_frames_and_world_states_match_online_for_all_layouts(self):
        for tape in self.bank:
            layout_index = int(tape.manifest["layout_index"])
            online = run_role_balanced_transport_episode("online", layout_index=layout_index)
            yoked = run_role_balanced_transport_episode("yoked", tape, layout_index=layout_index)
            with self.subTest(layout=layout_index):
                self.assertEqual(
                    [e["frame_hash"] for e in online["events"]],
                    [e["frame_hash"] for e in yoked["events"]],
                )
                self.assertEqual(
                    [e["world_pre_hash"] for e in online["events"]],
                    [e["world_pre_hash"] for e in yoked["events"]],
                )
                self.assertEqual(online["payload_delivered"], yoked["payload_delivered"])

    def test_static_snapshot_is_delayed_until_post_scout_phase_and_then_frozen(self):
        result = run_role_balanced_transport_episode("static", layout_index=0)
        scout_ids = {f"role-static-{a}" for a in ("agent-1", "agent-2", "agent-3")}
        before = [e for e in result["events"] if e["decision_tick"] < STATIC_SNAPSHOT_TICK]
        after = [e for e in result["events"] if e["decision_tick"] >= STATIC_SNAPSHOT_TICK]
        self.assertTrue(before)
        self.assertTrue(after)
        self.assertTrue(all(e["observation_field_tick"] == e["decision_tick"] for e in before))
        self.assertTrue(all(
            not (set(e["visible_trace_ids_evaluator_only"]) & scout_ids) for e in before
        ))
        self.assertTrue(all(
            e["observation_field_tick"] == STATIC_SNAPSHOT_TICK for e in after
        ))

    def test_all_arms_are_model_free_and_have_no_physical_actuation(self):
        for condition, tape in (
            ("online", None), ("static", None), ("yoked", self.bank[0])
        ):
            result = run_role_balanced_transport_episode(
                condition, tape, layout_index=0
            )
            self.assertEqual(result["model_calls"], 0)
            self.assertFalse(result["physical_actuation"])
            self.assertFalse(result["randomness_used"])
            self.assertFalse(result["confirmatory_experiment"])


if __name__ == "__main__":
    unittest.main()
