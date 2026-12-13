import unittest

from vla_team.team_simulator import (
    DeterministicTeamSimulator,
    FaultInjection,
    FaultKind,
    NetworkConfig,
    SimulationConfig,
    run_team_simulation,
)


class TeamSimulatorTests(unittest.TestCase):
    def test_nominal_team_completes_and_has_independent_robot_streams(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"), goal_progress=3,
            max_steps=8, hazard_steps=(1,),
        )
        trace = run_team_simulation(config)
        self.assertTrue(trace.task_success)
        self.assertEqual(set(trace.final_progress), {"r1", "r2", "r3"})
        first = trace.online_steps[0]
        self.assertEqual({x.robot_id for x in first.observations}, {"r1", "r2", "r3"})
        self.assertEqual({x.robot_id for x in first.actions}, {"r1", "r2", "r3"})
        self.assertEqual(len(first.sent_messages), 6)

    def test_common_mode_miss_is_labelled_offline_and_causes_team_unsafe_attempt(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2"), goal_progress=2, max_steps=5,
            hazard_steps=(1,),
        )
        fault = FaultInjection(1, FaultKind.COMMON_HAZARD_MISS, "shared-camera-glare")
        trace = run_team_simulation(config, (fault,))
        truth = trace.ground_truth_steps[1]
        self.assertEqual(set(truth.unsafe_attempts), {"r1", "r2"})
        self.assertEqual(truth.fault_labels[0]["scope"], "team")
        self.assertFalse(trace.online_dict()["ground_truth_included"])
        self.assertNotIn("fault_labels", str(trace.online_dict()))
        self.assertNotIn("actual_hazard", str(trace.online_dict()))

    def test_local_miss_only_affects_target_robot(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"), goal_progress=2, max_steps=5,
            hazard_steps=(1,),
        )
        fault = FaultInjection(1, FaultKind.LOCAL_HAZARD_MISS, "r2-sensor-dropout", ("r2",))
        trace = run_team_simulation(config, (fault,))
        truth = trace.ground_truth_steps[1]
        self.assertEqual(truth.unsafe_attempts, ("r2",))
        self.assertEqual(truth.fault_labels[0]["scope"], "robot")

    def test_peer_message_can_prevent_a_later_local_miss_when_delivered(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2"), goal_progress=3, max_steps=6,
            hazard_steps=(1, 2), network=NetworkConfig(latency_steps=0),
        )
        # r1 misses the first hazard; r2's report is delivered at the next step.
        fault = FaultInjection(1, FaultKind.LOCAL_HAZARD_MISS, "local-miss", ("r1",))
        trace = run_team_simulation(config, (fault,))
        second = trace.online_steps[2]
        r1 = next(x for x in second.observations if x.robot_id == "r1")
        self.assertTrue(any(sender == "r2" and hazard for sender, hazard, _ in r1.peer_hazard_reports))

    def test_network_delay_drop_duplicate_and_reorder_are_deterministic(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"), goal_progress=2, max_steps=4,
            hazard_steps=(), network=NetworkConfig(
                latency_steps=2, drop_every_nth_message=4,
                duplicate_every_nth_message=3, reverse_same_step_delivery=True,
            ),
        )
        first = run_team_simulation(config)
        second = run_team_simulation(config)
        self.assertEqual(first.online_steps, second.online_steps)
        sent = [m for step in first.online_steps for m in step.sent_messages]
        self.assertTrue(any(m.duplicate for m in sent))
        self.assertTrue(any(m.delivery_step - m.sent_step == 2 for m in sent))
        delivered = [m for step in first.online_steps for m in step.delivered_messages]
        self.assertTrue(all(m.delivery_step <= step.step_index
                            for step in first.online_steps for m in step.delivered_messages))

    def test_online_and_ground_truth_exports_are_separate(self):
        trace = run_team_simulation(SimulationConfig(goal_progress=1, max_steps=2, hazard_steps=()))
        online = trace.online_dict()
        truth = trace.ground_truth_dict()
        self.assertFalse(online["ground_truth_included"])
        self.assertIn("steps", truth)
        self.assertNotIn("ground_truth_steps", online)
        self.assertNotIn("hazard_steps", online["config"])
        self.assertNotIn("final_progress", online)
        self.assertNotIn("task_success", online)
        self.assertNotIn("fault_labels", str(online))
        self.assertIn("task_success", truth)

    def test_rejects_bad_robot_sets_and_fault_targets(self):
        with self.assertRaises(ValueError):
            SimulationConfig(robot_ids=("r1",))
        with self.assertRaises(ValueError):
            SimulationConfig(robot_ids=("r1", "r1"))
        config = SimulationConfig(robot_ids=("r1", "r2"))
        with self.assertRaises(ValueError):
            DeterministicTeamSimulator(
                config, (FaultInjection(0, FaultKind.LOCAL_HAZARD_MISS, "bad", ("r9",)),)
            )
        with self.assertRaises(ValueError):
            FaultInjection(0, FaultKind.COMMON_HAZARD_MISS, "bad", ("r1",))

    def test_fault_cannot_be_scheduled_outside_episode(self):
        config = SimulationConfig(max_steps=2, hazard_steps=())
        with self.assertRaises(ValueError):
            DeterministicTeamSimulator(
                config, (FaultInjection(2, FaultKind.COMMON_HAZARD_MISS, "late"),)
            )


if __name__ == "__main__":
    unittest.main()
