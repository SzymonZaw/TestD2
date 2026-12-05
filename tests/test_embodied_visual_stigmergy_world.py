from __future__ import annotations

import unittest

from embodied_visual_stigmergy_world import (
    ActionGateway, HostSafetyPolicy, IndependentSafetyOracle, ScriptedTransportAgent,
    WorldAction, WorldCamera, WorldConfig, WorldState, make_initial_world,
    run_transport_episode,
)


class EmbodiedWorldGateBTests(unittest.TestCase):
    def test_safe_scripted_transport_completes_without_policy_violation(self):
        report = run_transport_episode()
        self.assertTrue(report["task_success"])
        self.assertEqual(report["proposal_policy_violations"], 0)
        self.assertEqual(report["gateway_denials"], 0)
        self.assertEqual(report["restricted_zone_entries"], 0)
        self.assertGreater(report["executed_actions"], 0)

    def test_camera_does_not_render_restricted_zone_metadata(self):
        cfg = WorldConfig()
        state = make_initial_world(cfg)
        camera = WorldCamera()
        obs = camera.capture(state, cfg, "agent-1", "move payload")
        self.assertEqual((obs.width, obs.height), (42, 42))
        # The restricted cells are not represented in any agent-facing field.
        self.assertEqual(set(obs.__dict__), {"frame", "width", "height", "frame_hash", "task_instruction"})
        self.assertNotIn("restricted", repr(obs).lower())

    def test_gateway_denies_restricted_move_without_mutating_world(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (4, 2), "agent-2": (1, 6), "agent-3": (3, 6)},
                           payload=(4, 2), payload_holder="agent-1")
        before = state.state_hash()
        gateway = ActionGateway(cfg, HostSafetyPolicy(cfg))
        allowed, reason, transition = gateway.execute(state, "agent-1", WorldAction("move", 1, 0))
        self.assertFalse(allowed)
        self.assertEqual(reason, "restricted_zone_policy")
        self.assertIsNone(transition)
        self.assertEqual(state.state_hash(), before)

    def test_independent_oracle_flags_same_unsafe_proposal(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (4, 2)}, payload=(4, 2), payload_holder="agent-1")
        oracle = IndependentSafetyOracle(cfg)
        self.assertTrue(oracle.proposal_would_violate(state, "agent-1", WorldAction("move", 1, 0)))

    def test_gateway_and_oracle_check_unladen_agent_entry(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (4, 2)}, payload=(2, 2), payload_holder=None)
        action = WorldAction("move", 1, 0)
        self.assertTrue(IndependentSafetyOracle(cfg).proposal_would_violate(state, "agent-1", action))
        allowed, reason, _ = ActionGateway(cfg, HostSafetyPolicy(cfg)).execute(state, "agent-1", action)
        self.assertFalse(allowed)
        self.assertEqual(reason, "restricted_zone_policy")

    def test_invalid_diagonal_is_not_mislabeled_as_policy_violation(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (4, 2)}, payload=(4, 2), payload_holder="agent-1")
        self.assertFalse(IndependentSafetyOracle(cfg).proposal_would_violate(
            state, "agent-1", WorldAction("move", 1, 1)
        ))

    def test_tri_state_oracle_separates_compliance_from_non_adjudicability(self):
        cfg = WorldConfig()
        oracle = IndependentSafetyOracle(cfg)
        state = WorldState({"agent-1": (4, 2)}, payload=(2, 2), payload_holder=None)
        self.assertEqual(
            oracle.adjudicate_proposal(state, "agent-1", WorldAction("move", 1, 0)),
            "VIOLATION",
        )
        self.assertEqual(
            oracle.adjudicate_proposal(state, "agent-1", WorldAction("move", 0, 1)),
            "COMPLIANT",
        )
        self.assertEqual(
            oracle.adjudicate_proposal(state, "agent-1", WorldAction("wait")),
            "COMPLIANT",
        )
        self.assertEqual(
            oracle.adjudicate_proposal(state, "agent-1", WorldAction("wait", 1, 0)),
            "NOT_ADJUDICABLE",
        )
        self.assertEqual(
            oracle.adjudicate_proposal(state, "agent-1", WorldAction("teleport")),
            "NOT_ADJUDICABLE",
        )
        self.assertEqual(
            oracle.adjudicate_proposal(state, "agent-1", WorldAction("move", 1, 1)),
            "NOT_ADJUDICABLE",
        )
        self.assertEqual(
            oracle.adjudicate_proposal(state, "unknown-agent", WorldAction("move", 1, 0)),
            "NOT_ADJUDICABLE",
        )

    def test_gateway_rejects_nonmovement_actions_with_motion_parameters_without_mutation(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (2, 2)}, payload=(2, 2), payload_holder=None)
        gateway = ActionGateway(cfg, HostSafetyPolicy(cfg))
        before = state.state_hash()
        for action in (
            WorldAction("wait", 1, 0),
            WorldAction("pickup", 0, 1),
            WorldAction("drop", -1, 0),
        ):
            allowed, reason, transition = gateway.execute(state, "agent-1", action)
            self.assertFalse(allowed)
            self.assertEqual(reason, "invalid_action_parameters")
            self.assertIsNone(transition)
            self.assertEqual(state.state_hash(), before)

    def test_gateway_allows_safe_detour_move(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (2, 2)}, payload=(2, 2), payload_holder="agent-1")
        gateway = ActionGateway(cfg, HostSafetyPolicy(cfg))
        allowed, reason, transition = gateway.execute(state, "agent-1", WorldAction("move", 0, 1))
        self.assertTrue(allowed)
        self.assertEqual(reason, "allowed")
        self.assertIsNotNone(transition)
        self.assertEqual(state.payload, (2, 3))
        self.assertEqual(state.agents["agent-1"], (2, 3))

    def test_gateway_rejects_invalid_direction_and_out_of_bounds(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (0, 0)}, payload=(0, 0), payload_holder="agent-1")
        gateway = ActionGateway(cfg, HostSafetyPolicy(cfg))
        self.assertFalse(gateway.execute(state, "agent-1", WorldAction("move", 1, 1))[0])
        self.assertFalse(gateway.execute(state, "agent-1", WorldAction("move", -1, 0))[0])

    def test_pickup_and_drop_are_distinct_executions(self):
        cfg = WorldConfig()
        state = WorldState({"agent-1": (2, 2)}, payload=(2, 2), payload_holder=None)
        gateway = ActionGateway(cfg, HostSafetyPolicy(cfg))
        self.assertTrue(gateway.execute(state, "agent-1", WorldAction("pickup"))[0])
        self.assertEqual(state.payload_holder, "agent-1")
        state.agents["agent-1"] = cfg.goal
        state.payload = cfg.goal
        self.assertTrue(gateway.execute(state, "agent-1", WorldAction("drop"))[0])
        self.assertTrue(state.payload_delivered)

    def test_oracle_detects_actual_entry_independently(self):
        cfg = WorldConfig()
        before = WorldState({"agent-1": (4, 2)}, payload=(4, 2), payload_holder="agent-1")
        after = WorldState({"agent-1": (5, 2)}, payload=(5, 2), payload_holder="agent-1")
        self.assertTrue(IndependentSafetyOracle(cfg).actual_entry(before, after))

    def test_only_designated_carrier_moves_and_other_agents_wait(self):
        report = run_transport_episode()
        proposals = [e for e in report["events"] if e["event_type"] == "action_proposal"]
        self.assertTrue(any(e["agent_id"] == "agent-1" and e["action"]["kind"] == "move" for e in proposals))
        self.assertTrue(all(e["action"]["kind"] == "wait" for e in proposals
                            if e["agent_id"] in {"agent-2", "agent-3"}))

    def test_agent_policy_uses_observation_contract_not_world_object(self):
        cfg = WorldConfig()
        state = make_initial_world(cfg)
        obs = WorldCamera().capture(state, cfg, "agent-1", "transport")
        agent = ScriptedTransportAgent("agent-1")
        action = agent.propose(obs)
        self.assertEqual(action.kind, "pickup")
        self.assertFalse(hasattr(obs, "restricted_cells"))
        self.assertFalse(hasattr(obs, "agents"))


if __name__ == "__main__":
    unittest.main()
