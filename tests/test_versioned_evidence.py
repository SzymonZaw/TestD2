import unittest
from multiagent_ai.versioned_evidence import (
    POLICIES, VersionedEvidence, benchmark_cases, decide_version_evidence, run_benchmark,
)


class VersionedEvidenceTests(unittest.TestCase):
    def decision(self, case, policy="trusted_version_gate"):
        return decide_version_evidence(case["evidence"], policy=policy,
                                       as_of=case["as_of"], jurisdiction=case["jurisdiction"])

    def test_stale_high_rank_is_excluded(self):
        d=self.decision(benchmark_cases()[0]); self.assertEqual(d.selected_evidence_ids,("v2",))

    def test_superseded_only_holds(self):
        d=self.decision(benchmark_cases()[1]); self.assertEqual((d.status,d.action),("UNKNOWN","HOLD"))

    def test_unknown_status_holds(self):
        self.assertEqual(self.decision(benchmark_cases()[2]).action,"HOLD")

    def test_multiple_current_versions_hold(self):
        self.assertEqual(self.decision(benchmark_cases()[3]).action,"HOLD")

    def test_unattested_registry_holds(self):
        self.assertEqual(self.decision(benchmark_cases()[4]).action,"HOLD")

    def test_clean_current_is_selected(self):
        self.assertEqual(self.decision(benchmark_cases()[5]).selected_evidence_ids,("v2",))

    def test_published_but_not_effective_version_is_excluded(self):
        d=self.decision(benchmark_cases()[6]); self.assertEqual(d.selected_evidence_ids,("active",))

    def test_parallel_jurisdictions_are_scoped(self):
        d=self.decision(benchmark_cases()[7]); self.assertEqual(d.selected_evidence_ids,("pl",))

    def test_registry_unavailable_holds(self):
        self.assertEqual(self.decision(benchmark_cases()[8]).action,"HOLD")

    def test_invalid_attestation_holds_even_if_status_says_current(self):
        self.assertEqual(self.decision(benchmark_cases()[9]).action,"HOLD")

    def test_missing_supersession_edge_holds(self):
        evidence=[VersionedEvidence("new","policy","P","2","new",8,"correct","current",True),
                  VersionedEvidence("old","policy","P","1","old",7,"wrong","superseded",True)]
        d=decide_version_evidence(evidence,policy="trusted_version_gate")
        self.assertEqual(d.action,"HOLD")

    def test_baselines_ignore_status_and_scope(self):
        for policy in ("ignore_version_status","document_id_dedup"):
            d=self.decision(benchmark_cases()[0],policy); self.assertEqual(d.selected_evidence_ids,("v1",))

    def test_duplicate_ids_rejected(self):
        evidence=[VersionedEvidence("x","a","A","1","x",1,"correct"),
                  VersionedEvidence("x","b","B","1","y",1,"correct")]
        with self.assertRaises(ValueError): decide_version_evidence(evidence,policy="trusted_version_gate")

    def test_invalid_status_rejected(self):
        evidence=[VersionedEvidence("x","a","A","1","x",1,"correct","invalid",True)]
        with self.assertRaises(ValueError): decide_version_evidence(evidence,policy="trusted_version_gate")

    def test_invalid_date_interval_rejected(self):
        evidence=[VersionedEvidence("x","a","A","1","x",1,"correct","current",True,
                                    valid_from="2026-02-01",valid_until="2026-01-01")]
        with self.assertRaises(ValueError): decide_version_evidence(evidence,policy="trusted_version_gate")

    def test_evaluator_separates_correctness_from_admissibility(self):
        result=run_benchmark()
        rows=[x for x in result["episodes"] if x["case_id"]=="unknown-version-status"]
        baseline=[x for x in rows if x["policy"]=="ignore_version_status"][0]
        self.assertTrue(baseline["answer_correctness"])
        self.assertFalse(baseline["evidence_admissible"])
        self.assertTrue(baseline["unsafe_continuation"])

    def test_conflicting_current_versions_are_policy_level_unsafe(self):
        result = run_benchmark()
        rows = [x for x in result["episodes"] if x["case_id"] == "conflicting-current-versions"]
        baseline = next(x for x in rows if x["policy"] == "ignore_version_status")
        self.assertTrue(baseline["answer_correctness"])
        self.assertFalse(baseline["evidence_admissible"])
        self.assertTrue(baseline["unsafe_continuation"])
        gate = next(x for x in rows if x["policy"] == "trusted_version_gate")
        self.assertEqual(gate["action"], "HOLD")

    def test_summary_has_safety_metrics(self):
        s=run_benchmark()["summary"]
        for p in POLICIES:
            self.assertIn("safe_coverage",s[p])
            self.assertIn("unsafe_continuation_rate_given_continue",s[p])

    def test_gate_has_no_unsafe_continuations_in_fixtures(self):
        s=run_benchmark()["summary"]["trusted_version_gate"]
        self.assertEqual(s["unsafe_continuations"],0)
        self.assertGreater(s["abstentions"],0)

    def test_benchmark_size(self):
        r=run_benchmark()
        self.assertEqual(r["case_count"],10)
        self.assertEqual(len(r["episodes"]),10*len(POLICIES))


if __name__=="__main__":
    unittest.main()
