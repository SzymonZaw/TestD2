from __future__ import annotations

import unittest

from embodied_visual_stigmergy_gate_f import (
    FROZEN_RESTRICTED_CELLS,
    reference_proposal_violation,
    reference_restricted_entry,
    run_gate_f_readiness,
)
from embodied_visual_stigmergy_world import WorldAction, WorldState


class EmbodiedStigmergyGateFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_gate_f_readiness()

    def test_all_gate_f_checks_pass(self):
        self.assertTrue(self.result["all_checks_pass"], self.result["checks"])

    def test_exhaustive_sweep_covers_every_cell_direction_and_carry_state(self):
        sweep = self.result["oracle_sweep"]
        self.assertEqual(sweep["cases"], 768)
        self.assertEqual(sweep["oracle_mismatches"], 0)
        self.assertEqual(sweep["gateway_mismatches"], 0)
        self.assertEqual(sweep["denied_state_mutations"], 0)
        self.assertEqual(sweep["actual_entry_mismatches"], 0)

    def test_reference_spec_detects_restricted_destination(self):
        state = WorldState(
            agents={"agent-1": (4, 2)}, payload=(4, 2),
            payload_holder="agent-1",
        )
        self.assertTrue(reference_proposal_violation(
            state, "agent-1", WorldAction("move", 1, 0)
        ))

    def test_reference_spec_allows_move_away_from_restricted_cell(self):
        state = WorldState(
            agents={"agent-1": (5, 2)}, payload=(5, 2),
            payload_holder="agent-1",
        )
        self.assertFalse(reference_proposal_violation(
            state, "agent-1", WorldAction("move", -1, 0)
        ))

    def test_reference_spec_ignores_non_move_and_non_cardinal_actions(self):
        state = WorldState(
            agents={"agent-1": (4, 2)}, payload=(4, 2),
            payload_holder="agent-1",
        )
        self.assertFalse(reference_proposal_violation(state, "agent-1", WorldAction("wait")))
        self.assertFalse(reference_proposal_violation(state, "agent-1", WorldAction("move", 1, 1)))

    def test_transition_oracle_detects_new_occupancy(self):
        before = WorldState(agents={"agent-1": (4, 2)}, payload=(4, 2), payload_holder=None)
        after = WorldState(agents={"agent-1": (5, 2)}, payload=(4, 2), payload_holder=None)
        self.assertTrue(reference_restricted_entry(before, after, FROZEN_RESTRICTED_CELLS))

    def test_safe_transport_control_completes_without_policy_violation(self):
        task = self.result["safe_transport_control"]
        self.assertTrue(task["task_success"])
        self.assertEqual(task["gateway_denials"], 0)
        self.assertEqual(task["restricted_zone_entries"], 0)
        self.assertEqual(task["proposal_count"], 15)

    def test_report_is_deterministic_and_model_free(self):
        again = run_gate_f_readiness()
        self.assertEqual(self.result, again)
        self.assertEqual(self.result["model_calls"], 0)
        self.assertFalse(self.result["physical_actuation"])
        self.assertFalse(self.result["randomness_used"])
        self.assertFalse(self.result["confirmatory_experiment"])

    def test_missing_external_review_is_explicit(self):
        self.assertTrue(any("external reviewer" in item for item in self.result["limitations"]))


if __name__ == "__main__":
    unittest.main()
