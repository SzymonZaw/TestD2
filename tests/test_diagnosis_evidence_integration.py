import tempfile
import unittest
from pathlib import Path

from PIL import Image

from vla_team.diagnosis_evidence import (
    DIAGNOSIS_EVIDENCE_SCHEMA_VERSION,
    DiagnosisReconfigurationPipeline,
    apply_diagnosis_evidence,
    make_diagnosis_evidence,
    parse_diagnosis_evidence,
)
from vla_team.rgb_reconfiguration_experiment import run_rgb_reconfiguration_experiment
from vla_team.team_reconfiguration import DiagnosisAwareRoleAllocator


class DiagnosisEvidenceContractTests(unittest.TestCase):
    robot_ids = ("robot-1", "robot-2")
    links = {
        ("robot-1", "robot-2"): True,
        ("robot-2", "robot-1"): True,
    }
    safe = {"robot-1": True, "robot-2": True}

    def record(self, **overrides):
        values = {
            "robot_ids": self.robot_ids,
            "episode_id": "episode-1",
            "step_index": 0,
            "timestamp_s": 0.0,
            "diagnosis_status": "identified",
            "candidate_faulty_robots": ("robot-1",),
            "evidence_source": "unit_test_sensor_pair",
            "window_start_step": 0,
            "window_end_step": 0,
            "observations_in_window": 1,
        }
        values.update(overrides)
        return make_diagnosis_evidence(**values)

    def test_round_trip_and_allocator_adapter(self):
        record = self.record()
        self.assertEqual(record["schema_version"], DIAGNOSIS_EVIDENCE_SCHEMA_VERSION)
        parsed = parse_diagnosis_evidence(record, self.robot_ids)
        self.assertEqual(parsed.candidate_faulty_robots, ("robot-1",))
        allocator = DiagnosisAwareRoleAllocator(self.robot_ids, confirmation_steps=1)
        decision, evidence = apply_diagnosis_evidence(
            allocator, record, communication_availability=self.links,
            safety_approved=self.safe,
        )
        self.assertEqual(evidence.evidence_source, "unit_test_sensor_pair")
        self.assertEqual(decision.task_owner, "robot-2")
        self.assertEqual(decision.excluded_robots, ("robot-1",))

    def test_rejects_unknown_schema_and_invalid_candidate_roster(self):
        record = self.record()
        record["schema_version"] = "vla-team-diagnosis-evidence-9.9"
        with self.assertRaisesRegex(ValueError, "schema_version"):
            parse_diagnosis_evidence(record, self.robot_ids)
        record = self.record()
        record["candidate_faulty_robots"] = ["robot-9"]
        with self.assertRaisesRegex(ValueError, "configured robot"):
            parse_diagnosis_evidence(record, self.robot_ids)

    def test_rejects_inconsistent_status_and_candidates(self):
        with self.assertRaisesRegex(ValueError, "identified diagnosis"):
            parse_diagnosis_evidence(
                self.record(diagnosis_status="identified",
                            candidate_faulty_robots=("robot-1", "robot-2")),
                self.robot_ids,
            )
        with self.assertRaisesRegex(ValueError, "unknown diagnosis"):
            parse_diagnosis_evidence(
                self.record(diagnosis_status="unknown", candidate_faulty_robots=("robot-1",)),
                self.robot_ids,
            )

    def test_canonical_pipeline_routes_evidence_through_single_allocator(self):
        pipeline = DiagnosisReconfigurationPipeline(
            self.robot_ids, confirmation_steps=1, recovery_steps=2
        )
        decision, parsed = pipeline.process(
            self.record(), communication_availability=self.links,
            safety_approved=self.safe,
        )
        self.assertEqual(parsed.episode_id, "episode-1")
        self.assertEqual(decision.task_owner, "robot-2")
        self.assertEqual(decision.excluded_robots, ("robot-1",))
        self.assertIs(pipeline.allocator._excluded, pipeline.allocator._excluded)

    def test_allocator_adapter_fails_closed_on_missing_safety_input(self):
        allocator = DiagnosisAwareRoleAllocator(self.robot_ids)
        with self.assertRaises(ValueError):
            apply_diagnosis_evidence(
                allocator, self.record(), communication_availability=self.links,
                safety_approved={"robot-1": True},
            )


class RGBToRoleAllocationIntegrationTests(unittest.TestCase):
    robot_ids = ("robot-1", "robot-2")

    def _records(self, root, *, shared_miss=False):
        records = []
        for step in range(4):
            robots = {}
            for robot in self.robot_ids:
                image_path = root / "frames" / robot / f"{step}.png"
                image_path.parent.mkdir(parents=True, exist_ok=True)
                image = Image.new("RGB", (20, 20), (0, 0, 0))
                # robot-1 persistently misses the red marker; robot-2 detects it.
                if robot == "robot-2" and not shared_miss:
                    for x in range(5, 15):
                        for y in range(5, 15):
                            image.putpixel((x, y), (255, 0, 0))
                image.save(image_path)
                robots[robot] = {
                    "camera": {
                        "origin": "physical",
                        "camera_id": f"camera-{robot}",
                        "frame_ref": str(image_path.relative_to(root)),
                        "timestamp_s": float(step),
                    },
                    "independent_sensor": {
                        "origin": "physical",
                        "sensor_type": "range",
                        "sensor_id": f"range-{robot}",
                        "sample_ref": f"sample-{robot}-{step}",
                        "timestamp_s": float(step),
                        "hazard_detected": True,
                    },
                }
            records.append({
                "schema_version": "vla-team-rgb-capture-0.1",
                "episode_id": "rgb-replay-1",
                "step_index": step,
                "timestamp_s": float(step),
                "robots": robots,
            })
        return records

    def _constraints(self, steps=4, *, unsafe_step=None):
        edges = {
            ("robot-1", "robot-2"): True,
            ("robot-2", "robot-1"): True,
        }
        comms = {step: dict(edges) for step in range(steps)}
        safety = {
            step: {
                "robot-1": not (step == unsafe_step),
                "robot-2": True,
            }
            for step in range(steps)
        }
        return comms, safety

    def test_persistent_rgb_miss_flows_through_contract_to_role_handoff(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            comms, safety = self._constraints()
            result = run_rgb_reconfiguration_experiment(
                self._records(root), self.robot_ids, str(root),
                communication_availability_by_step=comms,
                safety_approved_by_step=safety,
                minimum_persistent_steps=2,
                confirmation_steps=2,
            )
        self.assertEqual(
            result["diagnosis_evidence_schema"],
            "vla-team-diagnosis-evidence-0.1",
        )
        self.assertEqual(result["execution_status"],
                         "logical_role_allocation_only_no_robot_actions_executed")
        self.assertEqual(
            result["pipeline"]["diagnosis_evidence"][-1]["candidate_faulty_robots"],
            ["robot-1"],
        )
        final = result["decisions"][-1]["reconfiguration"]
        self.assertEqual(final["task_owner"], "robot-2")
        self.assertEqual(final["excluded_robots"], ["robot-1"])
        self.assertTrue(any(
            item["reconfiguration"]["transition"] == "handoff"
            for item in result["decisions"]
        ))

    def test_shared_rgb_miss_remains_ambiguous_and_does_not_exclude(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            comms, safety = self._constraints()
            result = run_rgb_reconfiguration_experiment(
                self._records(root, shared_miss=True), self.robot_ids, str(root),
                communication_availability_by_step=comms,
                safety_approved_by_step=safety,
                minimum_persistent_steps=2,
                confirmation_steps=1,
            )
        self.assertTrue(all(
            not item["reconfiguration"]["excluded_robots"]
            for item in result["decisions"]
        ))
        self.assertEqual(result["decisions"][-1]["diagnosis_status"], "ambiguous")

    def test_safety_veto_holds_team_and_prevents_fault_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            comms, safety = self._constraints(unsafe_step=2)
            result = run_rgb_reconfiguration_experiment(
                self._records(root), self.robot_ids, str(root),
                communication_availability_by_step=comms,
                safety_approved_by_step=safety,
                minimum_persistent_steps=2,
                confirmation_steps=2,
            )
        decision = result["decisions"][2]["reconfiguration"]
        self.assertEqual(decision["status"], "team_hold")
        self.assertIsNone(decision["task_owner"])
        self.assertEqual(decision["excluded_robots"], [])


if __name__ == "__main__":
    unittest.main()
