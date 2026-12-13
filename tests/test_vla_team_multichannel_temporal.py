import unittest

from vla_team.diagnosability import DiagnosisStatus
from vla_team.multichannel_diagnosis import (
    MultiChannelTemporalHypothesisModel,
    diagnose_multichannel_trace,
)
from vla_team.multichannel_temporal_experiment import (
    controlled_hypothesis_traces,
    run_multichannel_temporal_experiment,
    ROBOT_IDS,
)


class MultiChannelTemporalDiagnosisTests(unittest.TestCase):
    def setUp(self):
        self.traces = controlled_hypothesis_traces()

    def model(self, horizon):
        return MultiChannelTemporalHypothesisModel(
            ROBOT_IDS,
            {
                hypothesis_id: frozenset({trace[:horizon]})
                for hypothesis_id, trace in self.traces.items()
            },
        )

    def test_short_window_preserves_multiple_equivalent_causes(self):
        observed = self.traces["nominal"][:1]
        result = diagnose_multichannel_trace(observed, self.model(1))
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(len(result.candidate_hypothesis_ids), 5)

    def test_longer_window_resolves_temporal_local_vs_common_signatures(self):
        observed = self.traces["multiple-local-perception"]
        result = diagnose_multichannel_trace(observed, self.model(3))
        self.assertEqual(result.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.identified_hypothesis_id, "multiple-local-perception")

    def test_two_step_window_cannot_yet_separate_one_local_from_two_local_faults(self):
        observed = self.traces["local-perception-r1"][:2]
        result = diagnose_multichannel_trace(observed, self.model(2))
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(
            result.candidate_hypothesis_ids,
            ("local-perception-r1", "multiple-local-perception"),
        )

    def test_missing_communication_expands_candidate_set(self):
        model = self.model(1)
        full = self.traces["nominal"][:1]
        masked = tuple(
            type(item)(
                item.action_alarms,
                item.perception_alarms,
                item.independent_hazard_cue,
                ((None, None), (None, None)),
            )
            for item in full
        )
        full_result = diagnose_multichannel_trace(full, model)
        masked_result = diagnose_multichannel_trace(masked, model)
        self.assertEqual(len(full_result.candidate_hypothesis_ids), 5)
        self.assertEqual(len(masked_result.candidate_hypothesis_ids), 6)
        self.assertIn("local-communication-r1-to-r2", masked_result.candidate_hypothesis_ids)

    def test_unavailable_communication_prevents_identifying_communication_fault(self):
        model = self.model(3)
        trace = self.traces["local-communication-r1-to-r2"]
        masked = tuple(
            type(item)(
                item.action_alarms,
                item.perception_alarms,
                item.independent_hazard_cue,
                ((None, None), (None, None)),
            )
            for item in trace
        )
        result = diagnose_multichannel_trace(masked, model)
        self.assertEqual(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(
            result.candidate_hypothesis_ids,
            ("local-communication-r1-to-r2", "nominal"),
        )

    def test_experiment_reports_all_horizons_and_missingness_conditions(self):
        report = run_multichannel_temporal_experiment()
        self.assertEqual(len(report["results"]), 6)
        rows = {
            (row["horizon_steps"], row["communication_condition"]): row
            for row in report["results"]
        }
        self.assertGreater(
            rows[(1, "communication_unavailable")]["mean_candidate_count"],
            rows[(1, "communication_observed")]["mean_candidate_count"],
        )
        self.assertEqual(rows[(3, "communication_observed")]["correct_identified"], 6)
        self.assertLess(
            rows[(3, "communication_unavailable")]["correct_identified"],
            rows[(3, "communication_observed")]["correct_identified"],
        )

    def test_temporal_model_rejects_mixed_horizons(self):
        with self.assertRaises(ValueError):
            MultiChannelTemporalHypothesisModel(
                ROBOT_IDS,
                {
                    "short": frozenset({self.traces["nominal"][:1]}),
                    "long": frozenset({self.traces["nominal"]}),
                },
            )


if __name__ == "__main__":
    unittest.main()
