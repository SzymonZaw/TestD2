import unittest

from vla_team.closed_loop_supervisor import (
    SupervisorConfig, SupervisorState, run_closed_loop_supervision,
)
from vla_team.evidence_diagnosis import EvidenceStep
from vla_team.two_channel_experiment import (
    PerceptionNoiseConfig, SensorEvidenceRecord, SensorEvidenceTrace,
)
from vla_team.uncertainty_supervisor_experiment import (
    POLICIES, run_uncertainty_supervisor_experiment,
)


class UncertaintySupervisorTests(unittest.TestCase):
    def make_trace(self, cues, flags=None, hazards=None):
        ids = ("r1", "r2")
        flags = flags or [(False, False) for _ in cues]
        hazards = hazards or [False for _ in cues]
        records = []
        for i, (cue, primary, hazard) in enumerate(zip(cues, flags, hazards)):
            evidence = EvidenceStep(i, ids, tuple(primary), cue)
            records.append(SensorEvidenceRecord(
                evidence, hazard, False, (), (), cue is None, (), (),
            ))
        return SensorEvidenceTrace(ids, tuple(records), PerceptionNoiseConfig())

    def test_unknown_stops_and_never_counts_as_clear(self):
        trace = self.make_trace([False, None, False, False])
        result = run_closed_loop_supervision(
            trace, goal_progress=10,
            config=SupervisorConfig(clear_steps_to_resume=2, rollback_progress_units=0),
        )
        self.assertIs(result.steps[1].supervisor_state, SupervisorState.STOPPED)
        self.assertIs(result.steps[2].supervisor_state, SupervisorState.STOPPED)
        self.assertIs(result.steps[3].supervisor_state, SupervisorState.ACTIVE)
        self.assertEqual(result.steps[2].reason, "waiting_for_clear_evidence")

    def test_unavailable_cue_does_not_trigger_rollback_when_disabled(self):
        trace = self.make_trace([False, None])
        result = run_closed_loop_supervision(
            trace, goal_progress=10,
            config=SupervisorConfig(rollback_progress_units=1, rollback_on_unavailable=False),
        )
        self.assertEqual(dict(result.steps[1].rollback_applied), {})

    def test_positive_evidence_still_triggers_rollback(self):
        trace = self.make_trace([False, True])
        result = run_closed_loop_supervision(
            trace, goal_progress=10,
            config=SupervisorConfig(rollback_progress_units=1, rollback_on_unavailable=False),
        )
        self.assertEqual(dict(result.steps[1].rollback_applied), {"r1": 1, "r2": 1})

    def test_policy_contracts_are_explicit(self):
        self.assertTrue(POLICIES["legacy_fail_closed_rollback"].rollback_on_unavailable)
        self.assertFalse(POLICIES["hazard_evidence_rollback"].rollback_on_unavailable)
        self.assertEqual(POLICIES["bounded_wait_recovery"].clear_steps_to_resume, 3)

    def test_paired_experiment_structure_and_determinism(self):
        kwargs = dict(seeds=(7, 8), steps=10, robots=2, hazard_period=2,
                      goal_progress=4, bootstrap_samples=100,
                      noise_parameters={"independent_common_dropout_probability": 0.2})
        first = run_uncertainty_supervisor_experiment(**kwargs)
        second = run_uncertainty_supervisor_experiment(**kwargs)
        self.assertEqual(first, second)
        self.assertEqual(first["design"]["seed_count"], 2)
        self.assertEqual(len(first["per_seed"]), 2)
        self.assertEqual(len(first["summary"]), 5)
        self.assertIn("unknown_hold", first["summary"])
        self.assertIn("None is UNKNOWN", first["design"]["unknown_semantics"])


if __name__ == "__main__":
    unittest.main()
