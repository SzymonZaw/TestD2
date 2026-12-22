import unittest
from multiagent_ai.m3_certificate_audit import (
    World, audit_certificate, exhaustive_soundness_check,
    hidden_common_cause_worlds,
)

class M3CertificateAuditTests(unittest.TestCase):
    def test_false_coverage_claim_detects_omitted_world(self):
        result = audit_certificate(
            hidden_common_cause_worlds(), "trace|merged|merged",
            ("shared_honest",), coverage_claimed=True,
            feasible_witness_ids=("shared_honest",))
        self.assertFalse(result.coverage_verified)
        self.assertFalse(result.certificate_valid)
        self.assertEqual(result.omitted_world_ids,
                         ("independent_registry_collision",))
        self.assertEqual(result.candidate_status, "UNKNOWN")
        self.assertEqual(result.reference_status, "AMBIGUOUS")

    def test_exact_joint_candidate_set_proves_ambiguity(self):
        result = audit_certificate(
            hidden_common_cause_worlds(), "trace|merged|merged",
            ("shared_honest", "independent_registry_collision"),
            coverage_claimed=True,
            feasible_witness_ids=("shared_honest",
                                  "independent_registry_collision"))
        self.assertTrue(result.coverage_verified)
        self.assertTrue(result.certificate_valid)
        self.assertEqual(result.candidate_status, "AMBIGUOUS")
        self.assertEqual(result.reference_status, "AMBIGUOUS")

    def test_repeated_reports_share_latent_channel_state(self):
        worlds = hidden_common_cause_worlds()
        collision = next(w for w in worlds
                         if w.world_id == "independent_registry_collision")
        self.assertEqual(collision.reported_batches[0],
                         collision.reported_batches[1])
        self.assertEqual(collision.channel_state,
                         "latent_registry_collision")

    def test_spurious_incompatible_candidate_is_not_counted(self):
        worlds = (World("real", "o", frozenset({"f0"})),
                  World("spurious", "other", frozenset({"f1"})))
        result = audit_certificate(
            worlds, "o", ("real", "spurious"), coverage_claimed=True,
            feasible_witness_ids=("real",))
        self.assertEqual(result.candidate_world_ids, ("real",))
        self.assertEqual(result.spurious_world_ids, ("spurious",))
        self.assertEqual(result.candidate_status, "IDENTIFIED")
        self.assertEqual(result.reference_status, "IDENTIFIED")

    def test_invalid_feasibility_witness_is_rejected(self):
        worlds = (World("real", "o", frozenset({"f0"})),)
        result = audit_certificate(
            worlds, "o", ("real",), coverage_claimed=True,
            feasible_witness_ids=("not-a-world",))
        self.assertEqual(result.candidate_status, "UNKNOWN")
        self.assertFalse(result.certificate_valid)

    def test_uncertified_coverage_returns_unknown(self):
        worlds = (World("real", "o", frozenset({"f0"})),)
        result = audit_certificate(
            worlds, "o", ("real",), coverage_claimed=False,
            feasible_witness_ids=("real",))
        self.assertEqual(result.candidate_status, "UNKNOWN")
        self.assertFalse(result.certificate_valid)

    def test_empty_exact_set_is_model_violation(self):
        worlds = (World("real", "o", frozenset({"f0"})),)
        result = audit_certificate(worlds, "absent", (),
                                   coverage_claimed=True)
        self.assertEqual(result.candidate_status, "MODEL_VIOLATION")
        self.assertEqual(result.reference_status, "MODEL_VIOLATION")

    def test_exhaustive_singleton_soundness(self):
        result = exhaustive_soundness_check()
        self.assertTrue(result["all_passed"])
        self.assertGreater(result["soundness_cases_checked"], 0)

if __name__ == "__main__":
    unittest.main()
