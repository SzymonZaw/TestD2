import unittest

from scripts.audit_correlated_channel_results import audit_result, EXPECTED_SCHEMA


def make_artifact():
    policies = (
        "or_stop", "unknown_hold", "hazard_evidence_rollback",
        "legacy_fail_closed_rollback", "bounded_wait_recovery",
    )
    metrics = {
        "unsafe_attempt_rate": {"mean": 0.1},
        "unsafe_attempt_rate_eligible": {"mean": 0.2},
        "task_completion_fraction": {"mean": 0.9},
        "stopped_fraction": {"mean": 0.3},
    }
    return {
        "schema_version": EXPECTED_SCHEMA,
        "design": {
            "shared_cause_grid": [0.0, 0.2],
            "independent_dropout_grid": [0.0],
            "scenario_count": 2,
            "seed_count": 2,
        },
        "scenarios": [
            {
                "cross_channel_common_miss_probability": shared,
                "independent_common_dropout_probability": 0.0,
                "report": {
                    "per_seed": [{}, {}],
                    "summary": {name: metrics for name in policies},
                    "shared_cause_diagnosis_summary": {
                        "shared_cause_steps": {"mean": 1.0},
                        "ambiguous_signature_fraction": {"mean": 1.0},
                        "identified_signature_fraction": {"mean": 0.0},
                    },
                },
            }
            for shared in (0.0, 0.2)
        ],
    }


class CorrelatedChannelAuditTests(unittest.TestCase):
    def test_valid_artifact_is_summarized(self):
        result = audit_result(make_artifact())
        self.assertTrue(result["valid"])
        self.assertEqual(result["scenario_count"], 2)
        self.assertEqual(result["seed_count_per_scenario"], 2)
        self.assertEqual(len(result["scenarios"]), 2)

    def test_rejects_missing_seed_records(self):
        artifact = make_artifact()
        artifact["scenarios"][0]["report"]["per_seed"].pop()
        with self.assertRaises(ValueError):
            audit_result(artifact)

    def test_rejects_incomplete_grid(self):
        artifact = make_artifact()
        artifact["scenarios"].pop()
        with self.assertRaises(ValueError):
            audit_result(artifact)

    def test_rejects_wrong_schema(self):
        artifact = make_artifact()
        artifact["schema_version"] = "wrong"
        with self.assertRaises(ValueError):
            audit_result(artifact)


if __name__ == "__main__":
    unittest.main()
