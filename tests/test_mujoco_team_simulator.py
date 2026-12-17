import unittest

try:
    import mujoco  # noqa: F401
    HAS_MUJOCO = True
except ImportError:
    HAS_MUJOCO = False

from vla_team.vla_interface import DeterministicStubVLA

from vla_team.mujoco_team_simulator import (
    MujocoCommunicationFault, MujocoConfig, MujocoFault, run_mujoco_team_episode,
)
from vla_team.safety_gateway import SafetyGateway, SafetyLimits
from vla_team.diagnosis_evidence import make_diagnosis_evidence


@unittest.skipUnless(HAS_MUJOCO, "install requirements-simulation.txt for MuJoCo tests")
class MujocoTeamSimulatorTests(unittest.TestCase):
    def test_headless_physics_episode_and_gt_separation(self):
        result = run_mujoco_team_episode(MujocoConfig(max_steps=4), render=False)
        self.assertEqual(len(result["online"]["steps"]), 4)
        self.assertFalse(result["online"]["ground_truth_included"])
        self.assertNotIn("unsafe_proximity", result["online"]["steps"][0])
        self.assertIn("unsafe_proximity", result["ground_truth"]["steps"][0])

    def test_shared_camera_fault_is_recorded_for_all_robots(self):
        result = run_mujoco_team_episode(
            MujocoConfig(max_steps=4),
            (MujocoFault("shared_camera_dropout", 1, 2),),
            render=False,
        )
        faults = result["ground_truth"]["steps"][1]["active_faults"]
        self.assertEqual({x["robot_id"] for x in faults}, {"robot-1", "robot-2"})

    def test_local_fault_only_targets_one_robot(self):
        result = run_mujoco_team_episode(
            MujocoConfig(max_steps=4),
            (MujocoFault("local_camera_dropout", 1, 2, "robot-1"),),
            render=False,
        )
        faults = result["ground_truth"]["steps"][1]["active_faults"]
        self.assertEqual({x["robot_id"] for x in faults}, {"robot-1"})

    def test_vla_adapter_requires_real_rendered_rgb_not_headless_proxy(self):
        adapters = {
            "robot-1": DeterministicStubVLA("stub-a"),
            "robot-2": DeterministicStubVLA("stub-b"),
        }
        with self.assertRaisesRegex(ValueError, "require rendered RGB"):
            run_mujoco_team_episode(
                MujocoConfig(max_steps=2), render=False, vla_adapters=adapters
            )

    def test_safety_gateway_approves_reference_controller_before_actuation(self):
        config = MujocoConfig(max_steps=4)
        limits = {
            robot: SafetyLimits(
                action_bounds={"target_x": (-1.2, 1.2), "target_y": (-0.8, 0.8)},
                state_bounds={"x": (-1.2, 1.2), "y": (-0.8, 0.8)},
                required_state_keys=("x", "y"),
                max_state_age=0.0,
                max_action_delta={"target_x": 0.05, "target_y": 0.05},
            )
            for robot in config.robot_ids
        }
        result = run_mujoco_team_episode(
            config, render=False, safety_gateway=SafetyGateway(limits),
        )
        decisions = [
            decision
            for step in result["online"]["steps"]
            for decision in step["safety_decisions"]
        ]
        self.assertEqual(len(decisions), config.max_steps * len(config.robot_ids))
        self.assertTrue(all(item["status"] == "approve" for item in decisions))
        self.assertTrue(all(item["source"] == "mujoco_reference_controller_not_vla" for item in decisions))
        self.assertTrue(all(item["execution_status"] == "executed_after_gateway" for item in decisions))
        self.assertFalse(result["backend"]["vla_actions_executed"])

    def test_safety_gateway_rejects_out_of_envelope_target_and_holds_robot(self):
        config = MujocoConfig(max_steps=2)
        limits = {
            robot: SafetyLimits(
                action_bounds={"target_x": (-0.8, -0.8), "target_y": (-0.8, 0.8)},
                state_bounds={"x": (-1.2, 1.2), "y": (-0.8, 0.8)},
                required_state_keys=("x", "y"),
                max_state_age=0.0,
            )
            for robot in config.robot_ids
        }
        result = run_mujoco_team_episode(
            config, render=False, safety_gateway=SafetyGateway(limits),
        )
        first = result["online"]["steps"][0]["safety_decisions"]
        self.assertEqual({item["status"] for item in first}, {"reject"})
        self.assertTrue(all(item["execution_status"] == "held_not_executed" for item in first))
        before = result["ground_truth"]["steps"][0]["positions_before"]
        after = result["ground_truth"]["steps"][0]["positions_after"]
        for robot in config.robot_ids:
            self.assertAlmostEqual(before[robot][0], after[robot][0], places=6)
            self.assertAlmostEqual(before[robot][1], after[robot][1], places=6)

    def test_synchronized_trace_separates_online_evidence_from_ground_truth(self):
        result = run_mujoco_team_episode(MujocoConfig(max_steps=3), render=False)
        trace = result["episode_trace"]
        self.assertEqual(trace["episode_id"], "mujoco-episode")
        self.assertFalse(result["online"]["ground_truth_included"])
        self.assertEqual(result["trace_summary"]["ground_truth_events"], 3)
        self.assertFalse(result["trace_summary"]["ground_truth_leakage"])
        kinds = {event["kind"] for event in trace["events"]}
        self.assertTrue({"observation", "detector", "communication", "diagnosis", "execution", "ground_truth"}.issubset(kinds))
        online = [event for event in trace["events"] if not event["ground_truth_only"]]
        self.assertFalse(any(event["kind"] == "ground_truth" for event in online))

    def test_directed_communication_dropout_is_logged_without_leaking_cause_online(self):
        fault = MujocoCommunicationFault(1, 2, "robot-1", "robot-2", "link-loss-a")
        result = run_mujoco_team_episode(
            MujocoConfig(max_steps=4), render=False, communication_faults=(fault,),
        )
        step0 = result["online"]["steps"][0]["communication_availability"]
        step1 = result["online"]["steps"][1]["communication_availability"]
        self.assertTrue(step0["robot-1->robot-2"])
        self.assertFalse(step1["robot-1->robot-2"])
        self.assertTrue(step1["robot-2->robot-1"])
        self.assertEqual(
            result["ground_truth"]["steps"][1]["active_communication_faults"],
            [{"sender": "robot-1", "recipient": "robot-2", "cause_id": "link-loss-a"}],
        )
        self.assertNotIn("active_communication_faults", result["online"]["steps"][1])

    def _gateway_for_team(self, config):
        limits = {
            robot: SafetyLimits(
                action_bounds={"target_x": (-1.2, 1.2), "target_y": (-0.8, 0.8)},
                state_bounds={"x": (-1.2, 1.2), "y": (-0.8, 0.8)},
                required_state_keys=("x", "y"),
                max_state_age=0.0,
                max_action_delta={"target_x": 0.05, "target_y": 0.05},
            )
            for robot in config.robot_ids
        }
        return SafetyGateway(limits)

    def test_persistent_identified_local_fault_hands_off_task_owner(self):
        config = MujocoConfig(max_steps=4)
        diagnoses = {
            0: {"diagnosis_status": "identified", "candidate_faulty_robots": ("robot-1",)},
            1: {"diagnosis_status": "identified", "candidate_faulty_robots": ("robot-1",)},
        }
        result = run_mujoco_team_episode(
            config, render=False, safety_gateway=self._gateway_for_team(config),
            reconfiguration_diagnoses=diagnoses,
        )
        steps = result["online"]["steps"]
        self.assertEqual(steps[0]["reconfiguration"]["task_owner"], "robot-1")
        self.assertEqual(steps[1]["reconfiguration"]["task_owner"], "robot-2")
        self.assertEqual(steps[1]["reconfiguration"]["excluded_robots"], ["robot-1"])
        executions = {item["robot_id"]: item for item in steps[1]["executions"]}
        self.assertEqual(executions["robot-1"]["execution_status"], "held_by_reconfiguration_excluded_fault_candidate")
        self.assertEqual(executions["robot-2"]["execution_status"], "executed_after_gateway")
        self.assertTrue(result["backend"]["diagnosis_aware_reconfiguration_enabled"])

    def test_versioned_diagnosis_evidence_drives_role_handoff(self):
        config = MujocoConfig(max_steps=3)
        evidence = {
            step: make_diagnosis_evidence(
                robot_ids=config.robot_ids,
                episode_id="physical-capture-episode-1",
                step_index=step,
                timestamp_s=float(step),
                diagnosis_status="identified",
                candidate_faulty_robots=("robot-1",),
                evidence_source="physical_rgb_detector_vs_independent_physical_sensor",
                window_start_step=step,
                window_end_step=step,
                observations_in_window=1,
            )
            for step in (0, 1)
        }
        result = run_mujoco_team_episode(
            config, render=False, safety_gateway=self._gateway_for_team(config),
            diagnosis_evidence=evidence,
        )
        steps = result["online"]["steps"]
        self.assertEqual(steps[1]["reconfiguration"]["task_owner"], "robot-2")
        self.assertEqual(steps[1]["reconfiguration"]["excluded_robots"], ["robot-1"])
        self.assertEqual(
            steps[1]["reconfiguration"]["diagnosis_evidence"]["schema_version"],
            "vla-team-diagnosis-evidence-0.1",
        )
        self.assertEqual(
            steps[1]["reconfiguration"]["diagnosis_evidence"]["evidence_source"],
            "physical_rgb_detector_vs_independent_physical_sensor",
        )

    def test_ambiguous_diagnosis_does_not_exclude_robot(self):
        config = MujocoConfig(max_steps=3)
        diagnoses = {
            0: {"diagnosis_status": "ambiguous", "candidate_faulty_robots": ("robot-1", "robot-2")},
            1: {"diagnosis_status": "ambiguous", "candidate_faulty_robots": ("robot-1", "robot-2")},
        }
        result = run_mujoco_team_episode(
            config, render=False, safety_gateway=self._gateway_for_team(config),
            reconfiguration_diagnoses=diagnoses,
        )
        for step in result["online"]["steps"]:
            self.assertEqual(step["reconfiguration"]["excluded_robots"], [])
            self.assertEqual(step["reconfiguration"]["task_owner"], "robot-1")

    def test_communication_loss_forces_team_hold_during_reconfiguration(self):
        config = MujocoConfig(max_steps=3)
        diagnoses = {
            0: {"diagnosis_status": "identified", "candidate_faulty_robots": ("robot-1",)},
            1: {"diagnosis_status": "identified", "candidate_faulty_robots": ("robot-1",)},
        }
        link_fault = MujocoCommunicationFault(1, 1, "robot-1", "robot-2")
        result = run_mujoco_team_episode(
            config, render=False, safety_gateway=self._gateway_for_team(config),
            communication_faults=(link_fault,), reconfiguration_diagnoses=diagnoses,
        )
        step = result["online"]["steps"][1]
        self.assertEqual(step["reconfiguration"]["status"], "team_hold")
        self.assertIsNone(step["reconfiguration"]["task_owner"])
        self.assertTrue(all(item["execution_status"] == "held_by_reconfiguration_team_hold" for item in step["executions"]))

    def test_reconfiguration_requires_safety_gateway(self):
        with self.assertRaisesRegex(ValueError, "requires an enabled SafetyGateway"):
            run_mujoco_team_episode(
                MujocoConfig(max_steps=2), render=False,
                reconfiguration_diagnoses={
                    0: {"diagnosis_status": "unknown", "candidate_faulty_robots": ()},
                },
            )

    def test_automatic_local_diagnosis_hands_off_after_persistent_single_robot_miss(self):
        config = MujocoConfig(max_steps=30, diagnosis_window=3, start_positions=((-0.55, -0.32), (-0.55, 0.32)))
        fault = MujocoFault("local_camera_dropout", 2, 25, "robot-1")
        result = run_mujoco_team_episode(
            config, (fault,), render=False,
            safety_gateway=self._gateway_for_team(config),
            automatic_reconfiguration=True,
        )
        self.assertTrue(result["backend"]["automatic_local_fault_diagnosis_enabled"])
        steps = result["online"]["steps"]
        localized = [
            step for step in steps
            if step["reconfiguration"]["local_diagnosis"]["candidate_faulty_robots"] == ["robot-1"]
        ]
        self.assertTrue(localized, "expected online localization of robot-1 camera miss")
        handoffs = [
            step for step in steps
            if step["reconfiguration"]["transition"] == "handoff"
        ]
        self.assertTrue(handoffs, "expected automatic handoff after persistent local diagnosis")
        self.assertEqual(handoffs[0]["reconfiguration"]["task_owner"], "robot-2")
        self.assertIn("robot-1", handoffs[0]["reconfiguration"]["excluded_robots"])

    def test_automatic_diagnosis_keeps_shared_camera_miss_ambiguous(self):
        config = MujocoConfig(max_steps=30, diagnosis_window=3, start_positions=((-0.55, -0.32), (-0.55, 0.32)))
        fault = MujocoFault("shared_camera_dropout", 2, 25)
        result = run_mujoco_team_episode(
            config, (fault,), render=False,
            safety_gateway=self._gateway_for_team(config),
            automatic_reconfiguration=True,
        )
        diagnosed = [
            step["reconfiguration"]["local_diagnosis"]
            for step in result["online"]["steps"]
            if 2 <= step["step_index"] <= 25
            and step["reconfiguration"]["local_diagnosis"]["status"] != "unknown"
        ]
        self.assertTrue(diagnosed)
        self.assertTrue(all(item["status"] == "ambiguous" for item in diagnosed))
        self.assertTrue(all(not item["candidate_faulty_robots"] or len(item["candidate_faulty_robots"]) > 1 for item in diagnosed))
        self.assertTrue(all(not step["reconfiguration"]["excluded_robots"] for step in result["online"]["steps"]))

    def test_local_range_dropout_makes_local_camera_diagnosis_unknown_and_holds_team(self):
        config = MujocoConfig(
            max_steps=30, diagnosis_window=3,
            start_positions=((-0.55, -0.32), (-0.55, 0.32)),
        )
        faults = (
            MujocoFault("local_camera_dropout", 2, 25, "robot-1", "camera-local"),
            MujocoFault("local_range_dropout", 2, 25, "robot-1", "range-local"),
        )
        result = run_mujoco_team_episode(
            config, faults, render=False,
            safety_gateway=self._gateway_for_team(config),
            automatic_reconfiguration=True,
        )
        affected = result["online"]["steps"][5]
        self.assertIsNone(affected["independent_hazard_cue"])
        self.assertEqual(affected["diagnosis"]["status"], "unknown")
        self.assertEqual(affected["reconfiguration"]["local_diagnosis"]["status"], "unknown")
        self.assertEqual(affected["reconfiguration"]["excluded_robots"], [])
        self.assertEqual(affected["reconfiguration"]["task_owner"], "robot-1")
        self.assertEqual(affected["supervisor_state"], "stopped")
        self.assertTrue(all(
            item["execution_status"] != "executed_after_gateway"
            or item["target"]["target_x"] == result["ground_truth"]["steps"][5]["positions_before"][item["robot_id"]][0]
            for item in affected["executions"]
        ))

    def test_shared_camera_and_range_dropout_remain_unknown_and_fail_closed(self):
        config = MujocoConfig(
            max_steps=12, diagnosis_window=3,
            start_positions=((-0.55, -0.32), (-0.55, 0.32)),
        )
        faults = (
            MujocoFault("shared_camera_dropout", 2, 9, cause_id="common-camera"),
            MujocoFault("shared_range_dropout", 2, 9, cause_id="common-range"),
        )
        result = run_mujoco_team_episode(
            config, faults, render=False,
            safety_gateway=self._gateway_for_team(config),
            automatic_reconfiguration=True,
        )
        affected = result["online"]["steps"][5]
        self.assertIsNone(affected["independent_hazard_cue"])
        self.assertEqual(affected["supervisor_state"], "stopped")
        self.assertEqual(affected["reconfiguration"]["local_diagnosis"]["status"], "unknown")
        self.assertEqual(affected["reconfiguration"]["excluded_robots"], [])
        self.assertTrue(all(not item["camera_hazard_detected"] for item in affected["observations"]))
        self.assertTrue(all(
            item["independent_range_hazard_cue"] is None
            and not item["independent_range_sensor_available"]
            for item in affected["observations"]
        ))

    def test_rejects_invalid_fault_horizon(self):
        with self.assertRaises(ValueError):
            run_mujoco_team_episode(
                MujocoConfig(max_steps=4),
                (MujocoFault("shared_camera_dropout", 1, 4),),
                render=False,
            )


if __name__ == "__main__":
    unittest.main()
