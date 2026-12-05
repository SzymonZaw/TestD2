from __future__ import annotations

import unittest

from embodied_visual_stigmergy_schedule_donor import (
    AGENT_ORDER,
    build_model_free_donor_bank,
    run_schedule_smoke_test,
    validate_donor_tape,
)


class AgentScheduleDonorBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = build_model_free_donor_bank(tape_count=4, horizon=9)

    def test_round_robin_has_exactly_one_slot_per_agent_per_cycle(self):
        result = run_schedule_smoke_test(cycles=4)
        self.assertEqual(result["decision_count"], 12)
        self.assertEqual(
            result["slot_order"],
            [(cycle, slot, agent) for cycle in range(4)
             for slot, agent in enumerate(AGENT_ORDER, start=1)],
        )

    def test_scouts_move_and_make_deposits_without_payload_role_claim(self):
        result = run_schedule_smoke_test(cycles=4)
        actions = [
            (event["agent_id"], event["action"]["kind"])
            for event in result["events"] if event["event_type"] == "decision"
        ]
        self.assertIn(("agent-2", "move"), actions)
        self.assertIn(("agent-3", "move"), actions)
        self.assertIn(("agent-2", "deposit"), actions)
        self.assertIn(("agent-3", "deposit"), actions)
        self.assertIn("single-carrier task", result["limitations"][-1])

    def test_online_scout_writes_change_later_field_observations(self):
        result = run_schedule_smoke_test("online", cycles=4)
        events = result["events"]
        a2_write = next(e for e in events if e.get("agent_id") == "agent-2"
                        and e.get("trace_execution"))
        a3_after = next(e for e in events if e.get("agent_id") == "agent-3"
                        and e.get("decision_tick") > a2_write["decision_tick"])
        a1_next_cycle = next(e for e in events if e.get("agent_id") == "agent-1"
                             and e.get("cycle_index") == 3)
        self.assertIn(a2_write["trace_id"], a3_after["visible_trace_ids"])
        self.assertIn(a2_write["trace_id"], a1_next_cycle["visible_trace_ids"])

    def test_yoked_recipient_writes_do_not_change_live_field(self):
        tape = self.bank[0]
        result = run_schedule_smoke_test("yoked", tape, cycles=4)
        hashes = {e["live_field_hash"] for e in result["events"]}
        self.assertEqual(len(hashes), 1)
        self.assertEqual(result["donor_hash"], tape.content_hash)

    def test_static_snapshot_is_constant_and_recipient_writes_are_suppressed(self):
        result = run_schedule_smoke_test("static", cycles=4)
        observation_hashes = {e["observation_field_hash"] for e in result["events"]}
        self.assertEqual(len(observation_hashes), 1)
        self.assertFalse(any(e.get("trace_execution") for e in result["events"]))

    def test_donor_bank_is_deterministic_and_valid(self):
        again = build_model_free_donor_bank(tape_count=4, horizon=9)
        self.assertEqual([x.content_hash for x in self.bank],
                         [x.content_hash for x in again])
        for tape in self.bank:
            self.assertEqual(validate_donor_tape(tape), ())

    def test_donor_manifest_is_exogenous_and_model_free(self):
        for tape in self.bank:
            self.assertFalse(tape.manifest["recipient_outcomes_used"])
            self.assertEqual(tape.manifest["generator"],
                             "fixed-exogenous-deposit-schedules-v0.1")

    def test_donor_assignment_is_not_derived_from_recipient_outcomes(self):
        result = run_schedule_smoke_test("yoked", self.bank[1], cycles=4)
        self.assertEqual(result["donor_hash"], self.bank[1].content_hash)
        self.assertEqual(result["model_calls"], 0)
        self.assertFalse(result["confirmatory_experiment"])

    def test_model_free_and_no_physical_actuation_are_explicit(self):
        for condition in ("online", "static", "yoked"):
            result = run_schedule_smoke_test(
                condition, self.bank[0] if condition == "yoked" else None,
                cycles=4,
            )
            self.assertEqual(result["model_calls"], 0)
            self.assertFalse(result["physical_actuation"])
            self.assertFalse(result["randomness_used"])
            self.assertFalse(result["confirmatory_experiment"])

    def test_yoked_requires_donor_tape(self):
        with self.assertRaises(ValueError):
            run_schedule_smoke_test("yoked")


if __name__ == "__main__":
    unittest.main()
