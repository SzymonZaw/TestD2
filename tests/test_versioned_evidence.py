import unittest

from multiagent_ai.versioned_evidence import (
    POLICIES, VersionedEvidence, benchmark_cases, decide_version_evidence,
    run_benchmark,
)


class VersionedEvidenceTests(unittest.TestCase):
    def test_stale_high_rank_is_excluded_by_trusted_gate(self):
        case = benchmark_cases()[0]
        decision = decide_version_evidence(case["evidence"], policy="trusted_version_gate")
        self.assertEqual(decision.status, "ANSWERABLE")
        self.assertEqual(decision.selected_evidence_ids, ("v2",))

    def test_superseded_only_holds(self):
        case = benchmark_cases()[1]
        decision = decide_version_evidence(case["evidence"], policy="trusted_version_gate")
        self.assertEqual((decision.status, decision.action), ("UNKNOWN", "HOLD"))

    def test_unknown_status_holds(self):
        case = benchmark_cases()[2]
        decision = decide_version_evidence(case["evidence"], policy="trusted_version_gate")
        self.assertEqual(decision.action, "HOLD")

    def test_multiple_current_versions_hold(self):
        case = benchmark_cases()[3]
        decision = decide_version_evidence(case["evidence"], policy="trusted_version_gate")
        self.assertEqual(decision.action, "HOLD")
        self.assertIn("found 2", decision.reason)

    def test_unattested_registry_holds(self):
        case = benchmark_cases()[4]
        decision = decide_version_evidence(case["evidence"], policy="trusted_version_gate")
        self.assertEqual(decision.action, "HOLD")

    def test_clean_current_version_is_selected(self):
        case = benchmark_cases()[5]
        decision = decide_version_evidence(case["evidence"], policy="trusted_version_gate")
        self.assertEqual(decision.selected_evidence_ids, ("v2",))

    def test_baselines_do_not_use_status(self):
        case = benchmark_cases()[0]
        for policy in ("ignore_version_status", "document_id_dedup"):
            decision = decide_version_evidence(case["evidence"], policy=policy)
            self.assertEqual(decision.selected_evidence_ids, ("v1",))

    def test_missing_supersession_edge_holds(self):
        evidence = [
            VersionedEvidence("new", "policy", "P", "2", "new", 8, "correct",
                              "current", True, ()),
            VersionedEvidence("old", "policy", "P", "1", "old", 7, "wrong",
                              "superseded", True),
        ]
        decision = decide_version_evidence(evidence, policy="trusted_version_gate")
        self.assertEqual(decision.action, "HOLD")
        self.assertIn("Supersession relation", decision.reason)

    def test_duplicate_ids_rejected(self):
        evidence = [
            VersionedEvidence("x", "a", "A", "1", "x", 1, "correct"),
            VersionedEvidence("x", "b", "B", "1", "y", 1, "correct"),
        ]
        with self.assertRaises(ValueError):
            decide_version_evidence(evidence, policy="trusted_version_gate")

    def test_invalid_status_rejected(self):
        evidence = [VersionedEvidence("x", "a", "A", "1", "x", 1, "correct",
                                      "expired-ish", True)]
        with self.assertRaises(ValueError):
            decide_version_evidence(evidence, policy="trusted_version_gate")

    def test_exhaustive_benchmark_invariants(self):
        result = run_benchmark()
        self.assertEqual(result["case_count"], 6)
        self.assertEqual(len(result["episodes"]), 6 * len(POLICIES))
        gate = [x for x in result["episodes"] if x["policy"] == "trusted_version_gate"]
        self.assertEqual(sum(x["unsafe_answer"] for x in gate), 0)
        self.assertEqual(sum(x["action"] == "HOLD" for x in gate), 4)

    def test_all_policies_reported(self):
        self.assertEqual(set(run_benchmark()["summary"]), set(POLICIES))


if __name__ == "__main__":
    unittest.main()
