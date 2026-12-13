import unittest

from vla_team.closed_loop_supervisor import (
    SupervisorConfig, SupervisorState, run_closed_loop_supervision,
)
from vla_team.evidence_diagnosis import EvidenceStep
from vla_team.two_channel_experiment import (
    PerceptionNoiseConfig, SensorEvidenceRecord, SensorEvidenceTrace,
)
from vla_team.uncertainty_supervisor_experiment import (
    POLICIES, inject_cross_channel_common_cause, run_uncertainty_supervisor_experiment,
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


    def test_shared_cause_forces_both_channels_clear_and_is_offline_only(self):
        trace = self.make_trace(
            [True, True, True],
            flags=[(True, True), (True, False), (False, False)],
            hazards=[False, True, True],
        )
        stressed = inject_cross_channel_common_cause(trace, probability=1.0, seed=17)
        self.assertEqual(stressed.records[0].evidence.primary_flags, (True, True))
        self.assertEqual(stressed.records[0].evidence.independent_hazard_cue, True)
        for record in stressed.records[1:]:
            self.assertEqual(record.evidence.primary_flags, (False, False))
            self.assertIs(record.evidence.independent_hazard_cue, False)
            self.assertTrue(record.cross_channel_common_miss_sampled)
        online = stressed.online_dict()
        self.assertNotIn("cross_channel_common_miss_sampled", str(online))
        self.assertNotIn("actual_hazard", str(online))
        self.assertTrue(all(
            row["cross_channel_common_miss_sampled"]
            for row in stressed.ground_truth_dict()["steps"][1:]
        ))

    def test_shared_cause_experiment_reports_ambiguous_signature(self):
        report = run_uncertainty_supervisor_experiment(
            seeds=(3, 4), steps=10, robots=2, hazard_period=2,
            goal_progress=4, bootstrap_samples=100,
            cross_channel_common_miss_probability=1.0,
        )
        self.assertEqual(report["design"]["cross_channel_common_miss_probability"], 1.0)
        for row in report["per_seed"]:
            metrics = row["policies"]["unknown_hold"]
            self.assertGreater(metrics["shared_cause_steps"], 0)
            self.assertEqual(metrics["ambiguous_signature_fraction"], 1.0)
            self.assertEqual(metrics["identified_signature_fraction"], 0.0)

    def test_shared_cause_probability_is_validated(self):
        with self.assertRaises(ValueError):
            inject_cross_channel_common_cause(
                self.make_trace([False]), probability=1.1, seed=1,
            )


if __name__ == "__main__":
    unittest.main()
