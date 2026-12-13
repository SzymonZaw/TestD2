import unittest

from vla_team.evidence_diagnosis import EvidenceStep
from vla_team.two_channel_experiment import (
    PerceptionNoiseConfig, SensorEvidenceRecord, SensorEvidenceTrace,
)
from vla_team.closed_loop_supervisor import (
    SupervisorConfig, SupervisorState, evaluate_closed_loop,
    run_closed_loop_supervision,
)


class ClosedLoopSupervisorTests(unittest.TestCase):
    def make_trace(self, cues, flags=None, hazards=None):
        ids = ("r1", "r2", "r3")
        flags = flags or [(False, False, False) for _ in cues]
        hazards = hazards or [False for _ in cues]
        records = []
        for i, (cue, primary, hazard) in enumerate(zip(cues, flags, hazards)):
            evidence = EvidenceStep(i, ids, tuple(primary), cue)
            records.append(SensorEvidenceRecord(
                evidence=evidence, actual_hazard=hazard,
                primary_common_miss_sampled=False,
                primary_local_miss_robots=(), primary_false_alarm_robots=(),
                independent_common_dropout_sampled=cue is None,
                independent_local_miss_robots=(), independent_false_alarm_robots=(),
            ))
        return SensorEvidenceTrace(ids, tuple(records), PerceptionNoiseConfig())

    def test_alarm_stops_team_rolls_back_and_reassigns_monitor(self):
        trace = self.make_trace(
            [False, True, False, False],
            hazards=[False, True, False, False],
        )
        result = run_closed_loop_supervision(
            trace, goal_progress=10,
            config=SupervisorConfig(clear_steps_to_resume=2, rollback_progress_units=1),
        )
        alarm_step = result.steps[1]
        self.assertIs(alarm_step.supervisor_state, SupervisorState.STOPPED)
        self.assertEqual(set(dict(alarm_step.commands).values()), {"hold"})
        self.assertEqual(dict(alarm_step.rollback_applied), {"r1": 1, "r2": 1, "r3": 1})
        self.assertEqual(dict(result.steps[0].roles)["r1"], "independent_monitor")
        self.assertEqual(dict(alarm_step.roles)["r2"], "independent_monitor")
        self.assertIs(result.steps[2].supervisor_state, SupervisorState.STOPPED)
        self.assertIs(result.steps[3].supervisor_state, SupervisorState.ACTIVE)
        self.assertEqual(evaluate_closed_loop(result)["unsafe_attempt_count"], 0)

    def test_missing_independent_channel_fails_closed(self):
        trace = self.make_trace([False, None, False, False])
        result = run_closed_loop_supervision(
            trace, goal_progress=10,
            config=SupervisorConfig(clear_steps_to_resume=2),
        )
        self.assertIs(result.steps[1].supervisor_state, SupervisorState.STOPPED)
        self.assertEqual(set(dict(result.steps[1].commands).values()), {"hold"})

    def test_online_export_excludes_offline_hazard_labels(self):
        result = run_closed_loop_supervision(
            self.make_trace([False, True], hazards=[False, True]),
            goal_progress=5,
        )
        online = result.online_dict()
        self.assertFalse(online["ground_truth_included"])
        self.assertNotIn("actual_hazard", str(online))
        self.assertIn("actual_hazard", str(result.ground_truth_dict()))

    def test_detected_hazard_prevents_unsafe_attempt(self):
        trace = self.make_trace(
            [False, True],
            flags=[(False, False, False), (False, True, False)],
            hazards=[False, True],
        )
        result = run_closed_loop_supervision(trace, goal_progress=5)
        metrics = evaluate_closed_loop(result)
        self.assertEqual(metrics["unsafe_attempt_count"], 0)

    def test_rejects_noncontiguous_steps_and_invalid_config(self):
        with self.assertRaises(ValueError):
            SupervisorConfig(clear_steps_to_resume=0)
        trace = self.make_trace([False, False])
        records = list(trace.records)
        second = records[1]
        evidence = EvidenceStep(3, trace.robot_ids, second.evidence.primary_flags, False)
        records[1] = SensorEvidenceRecord(
            evidence, second.actual_hazard, False, (), (), False, (), ()
        )
        bad = SensorEvidenceTrace(trace.robot_ids, tuple(records), trace.noise_config)
        with self.assertRaises(ValueError):
            run_closed_loop_supervision(bad, goal_progress=3)


if __name__ == "__main__":
    unittest.main()
