import unittest

from vla_team.diagnosability import DiagnosisStatus
from vla_team.evidence_diagnosis import EvidenceStep, diagnose_temporal_evidence


class TemporalEvidenceDiagnosisTests(unittest.TestCase):
    def make(self, index, flags, cue):
        return EvidenceStep(index, ("r1", "r2", "r3"), tuple(flags), cue)

    def test_persistent_independent_cue_exposes_team_wide_primary_miss(self):
        result = diagnose_temporal_evidence((
            self.make(4, (False, False, False), True),
            self.make(5, (False, False, False), True),
            self.make(6, (False, False, False), True),
        ))
        self.assertIs(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertTrue(result.persistent_corroboration)
        self.assertEqual(result.corroborated_miss_steps, 3)
        self.assertIn("common_cause_miss", result.candidate_hypothesis_ids)
        self.assertIn("independent_cue_false_positive", result.candidate_hypothesis_ids)

    def test_single_corroboration_is_not_called_persistent(self):
        result = diagnose_temporal_evidence((
            self.make(0, (False, False, False), True),
            self.make(1, (False, False, False), False),
        ))
        self.assertFalse(result.persistent_corroboration)
        self.assertEqual(result.corroborated_miss_steps, 1)

    def test_mixed_primary_flags_do_not_force_local_causal_claim(self):
        result = diagnose_temporal_evidence((
            self.make(0, (False, True, False), True),
        ))
        self.assertIs(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertIn("local_miss:r1,r3", result.candidate_hypothesis_ids)
        self.assertIn("false_alarm:r2", result.candidate_hypothesis_ids)

    def test_positive_cue_with_all_primary_flags_true_keeps_cue_false_positive_alternative(self):
        result = diagnose_temporal_evidence((
            self.make(0, (True, True, True), True),
        ))
        self.assertIs(result.status, DiagnosisStatus.AMBIGUOUS)
        self.assertIn("nominal_hazard_detected", result.candidate_hypothesis_ids)
        self.assertIn("false_alarm:r1,r2,r3", result.candidate_hypothesis_ids)
        self.assertIn("independent_cue_false_positive", result.candidate_hypothesis_ids)

    def test_negative_cue_does_not_prove_nominal_clear(self):
        result = diagnose_temporal_evidence((
            self.make(0, (False, False, False), False),
            self.make(1, (False, False, False), False),
        ))
        self.assertIn("nominal_clear", result.candidate_hypothesis_ids)
        self.assertIn("primary_and_independent_cue_miss", result.candidate_hypothesis_ids)
        self.assertIs(result.status, DiagnosisStatus.AMBIGUOUS)

    def test_unavailable_cue_returns_insufficient_evidence(self):
        result = diagnose_temporal_evidence((self.make(0, (False, False, False), None),))
        self.assertIs(result.status, DiagnosisStatus.UNKNOWN)
        self.assertEqual(result.candidate_hypothesis_ids, ("insufficient_independent_evidence",))

    def test_rejects_non_contiguous_steps_and_invalid_threshold(self):
        with self.assertRaises(ValueError):
            diagnose_temporal_evidence((
                self.make(0, (False, False, False), True),
                self.make(2, (False, False, False), True),
            ))
        with self.assertRaises(ValueError):
            diagnose_temporal_evidence((self.make(0, (False, False, False), True),),
                                       minimum_persistent_steps=0)

    def test_rejects_mismatched_robot_order(self):
        first = self.make(0, (False, False, False), True)
        second = EvidenceStep(1, ("r2", "r1", "r3"), (False, False, False), True)
        with self.assertRaises(ValueError):
            diagnose_temporal_evidence((first, second))


if __name__ == "__main__":
    unittest.main()
