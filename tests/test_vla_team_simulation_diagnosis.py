import unittest

from vla_team.diagnosability import DiagnosisStatus
from vla_team.simulation_diagnosis import (
    build_simulator_hypothesis_model,
    diagnose_online_trace,
    evaluate_simulation_diagnoses,
)
from vla_team.team_simulator import (
    FaultInjection,
    FaultKind,
    SimulationConfig,
    run_team_simulation,
)


class SimulationDiagnosisTests(unittest.TestCase):
    def test_common_mode_miss_is_ambiguous_with_nominal_clear(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"), goal_progress=2,
            max_steps=4, hazard_steps=(1,),
        )
        trace = run_team_simulation(
            config,
            (FaultInjection(1, FaultKind.COMMON_HAZARD_MISS, "shared-glare"),),
        )
        diagnoses = diagnose_online_trace(trace)
        result = diagnoses[1]
        self.assertIs(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(
            set(result.candidate_hypothesis_ids),
            {"nominal_clear", "common_cause_miss"},
        )

    def test_local_miss_is_ambiguous_with_complementary_false_alarms(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"), goal_progress=2,
            max_steps=4, hazard_steps=(1,),
        )
        trace = run_team_simulation(
            config,
            (FaultInjection(1, FaultKind.LOCAL_HAZARD_MISS, "r1-dropout", ("r1",)),),
        )
        result = diagnose_online_trace(trace)[1]
        self.assertIs(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertIn("local_miss:r1", result.candidate_hypothesis_ids)
        self.assertIn("false_alarm:r2,r3", result.candidate_hypothesis_ids)

    def test_nominal_detected_hazard_has_singleton_signature(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"), goal_progress=2,
            max_steps=4, hazard_steps=(1,),
        )
        trace = run_team_simulation(config)
        result = diagnose_online_trace(trace)[1]
        self.assertIs(result.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.identified_hypothesis_id, "nominal_hazard_detected")

    def test_offline_evaluation_uses_ground_truth_but_online_diagnosis_does_not(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2"), goal_progress=2,
            max_steps=4, hazard_steps=(1,),
        )
        trace = run_team_simulation(
            config,
            (FaultInjection(1, FaultKind.COMMON_HAZARD_MISS, "shared-failure"),),
        )
        metrics = evaluate_simulation_diagnoses(trace)
        self.assertEqual(metrics["episodes"], len(trace.online_steps))
        self.assertEqual(metrics["set_valued_coverage"], 1.0)
        self.assertEqual(metrics["identified_fraction"], 0.0)
        self.assertEqual(metrics["selective_risk"], 0.0)

    def test_model_rejects_invalid_robot_sets(self):
        with self.assertRaises(ValueError):
            build_simulator_hypothesis_model(("r1",))
        with self.assertRaises(ValueError):
            build_simulator_hypothesis_model(("r1", "r1"))


if __name__ == "__main__":
    unittest.main()
