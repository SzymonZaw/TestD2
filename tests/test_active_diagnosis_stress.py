import random
import unittest

from multiagent_ai.active_diagnosis_correlation_sweep import run_correlation_sweep
from multiagent_ai.active_diagnosis_stress import (
    POLICIES, Probe, _make_episode, _observe, _observe_independent_verifier, _run, run_stress
)

class ActiveDiagnosisStressTests(unittest.TestCase):
    def _episode(self, probes, *, actual=0, passive=frozenset({0,1}), common=False):
        return {"n":2,"faults":(frozenset({"retrieval","truncation"}),
                frozenset({"retrieval","aggregation"})),
                "actual":actual,"passive":passive,"probes":tuple(probes),
                "common_shock":common}

    def test_multi_fault_hypotheses_require_exact_set_identification(self):
        p=Probe("split",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0)
        ep=self._episode([p])
        r=_run(ep,"minimax_safe",1.0,random.Random(1))
        self.assertTrue(r["correct"])
        self.assertTrue(r["identified"])

    def test_no_safe_informative_probe_leaves_case_unresolved(self):
        p=Probe("unsafe",("left","right"),frozenset({0,1}),
                frozenset({0}),0.5,0.0)
        r=_run(self._episode([p]),"minimax_safe",4.0,random.Random(2))
        self.assertEqual(r["queries"],0)
        self.assertTrue(r["unresolved"])
        self.assertFalse(r["unsafe_probe"])

    def test_false_safety_certificate_is_detected_as_unsafe_execution(self):
        p=Probe("false_cert",("left","right"),frozenset({1}),
                frozenset({0,1}),0.5,0.0)
        r=_run(self._episode([p]),"minimax_safe",4.0,random.Random(3))
        self.assertTrue(r["unsafe_probe"])
        self.assertEqual(r["unsafe_probe_events"],1)

    def test_correlated_common_shock_can_create_false_identification(self):
        p=Probe("one",("a","b"),frozenset({0,1}),
                frozenset({0,1}),0.5,0.0)
        r=_run(self._episode([p],common=True),"minimax_safe",1.0,random.Random(4))
        self.assertTrue(r["false_identification"])
        self.assertFalse(r["correct"])

    def test_adaptive_sequence_can_refine_multiple_fault_hypotheses(self):
        first=Probe("a_first",("L","L","R","R"),frozenset({0,1,2,3}),
                    frozenset({0,1,2,3}),1.0,0.0)
        second=Probe("b_second",("x","y","x","y"),frozenset({0,1,2,3}),
                     frozenset({0,1,2,3}),1.0,0.0)
        ep={"n":4,"faults":(frozenset({"a","b"}),frozenset({"a","c"}),
             frozenset({"d","e"}),frozenset({"d","f"})),
            "actual":0,"passive":frozenset({0,1,2,3}),
            "probes":(first,second),"common_shock":False}
        r=_run(ep,"minimax_safe",2.0,random.Random(5))
        self.assertTrue(r["correct"])
        self.assertEqual(r["queries"],2)
        self.assertEqual(r["query_cost"],2.0)

    def test_budget_is_respected(self):
        p=Probe("expensive",("a","b"),frozenset({0,1}),
                frozenset({0,1}),3.0,0.0)
        r=_run(self._episode([p]),"minimax_safe",2.0,random.Random(6))
        self.assertEqual(r["queries"],0)
        self.assertEqual(r["query_cost"],0.0)

    def test_stress_run_reproducible_and_has_all_policy_budget_cells(self):
        a=run_stress(episodes_per_seed=8,seed_count=2,seed_start=10,
                     bootstrap_samples=100,budgets=(1.0,2.0))
        b=run_stress(episodes_per_seed=8,seed_count=2,seed_start=10,
                     bootstrap_samples=100,budgets=(1.0,2.0))
        self.assertEqual(a,b)
        self.assertEqual(a["total_episodes"],16)
        self.assertEqual(set(a["results"]),set(POLICIES))
        self.assertEqual(set(a["results"]["minimax_safe"]),{"1.0","2.0"})
        self.assertTrue(a["generator_features"]["adaptive_sequences"].startswith("policies repeatedly"))


    def test_risk_coverage_and_matched_cost_outputs_are_present(self):
        result=run_stress(episodes_per_seed=6,seed_count=2,seed_start=13,
                          bootstrap_samples=100,budgets=(1.0,2.0))
        self.assertEqual(set(result["risk_coverage_frontier"]),set(POLICIES))
        self.assertEqual(len(result["risk_coverage_frontier"]["minimax_safe"]),2)
        self.assertEqual(set(result["matched_realized_cost_strata_at_max_budget"]),set(POLICIES))
        for policy in POLICIES:
            bands=result["matched_realized_cost_strata_at_max_budget"][policy]
            self.assertEqual(sum(x["episodes"] for x in bands),12)


    def test_risk_aware_policy_requires_independent_safety_certificate(self):
        p=Probe("needs_audit",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset())
        r=_run(self._episode([p]),"risk_aware_minimax",2.0,random.Random(7))
        self.assertEqual(r["queries"],0)
        self.assertTrue(r["unresolved"])

    def test_risk_aware_policy_applies_union_bound_before_probe(self):
        p=Probe("audited",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.03,0.0)
        r=_run(self._episode([p]),"risk_aware_minimax",2.0,random.Random(8),
               safety_risk_budget=0.05)
        self.assertEqual(r["queries"],0)
        self.assertTrue(r["unresolved"])

    def test_risk_aware_policy_cross_checks_primary_observation(self):
        p=Probe("audited",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        r=_run(self._episode([p],common=True),"risk_aware_minimax",2.0,
               random.Random(9),safety_risk_budget=0.05)
        self.assertTrue(r["unknown"])
        self.assertFalse(r["identified"])
        self.assertFalse(r["false_identification"])

    def test_risk_aware_policy_can_identify_when_channels_agree(self):
        p=Probe("audited",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        r=_run(self._episode([p]),"risk_aware_minimax",2.0,
               random.Random(10),safety_risk_budget=0.05)
        self.assertTrue(r["correct"])
        self.assertEqual(r["queries"],1)

    def test_generated_validator_is_separate_and_rate_is_configurable(self):
        ep=_make_episode(random.Random(101),common_shock_rate=0.0,
                         false_certificate_rate=0.08,
                         validation_false_certificate_rate=0.002)
        self.assertTrue(all(p.validation_false_positive_bound==0.002 for p in ep["probes"]))
        self.assertTrue(all(isinstance(p.validated_safe,frozenset) for p in ep["probes"]))
        self.assertTrue(all(len(p.true_safe) >= (62*ep["n"]+99)//100 for p in ep["probes"]))


    def test_paired_comparison_includes_risk_aware_policy(self):
        result=run_stress(episodes_per_seed=6,seed_count=2,seed_start=17,
                          bootstrap_samples=100,budgets=(1.0,2.0))
        key="risk_aware_minimax_minus_minimax_at_budget_2"
        self.assertIn(key,result["paired_differences_at_max_budget"])
        for policy in POLICIES:
            for summary in result["results"][policy].values():
                self.assertEqual(summary["episodes_exceeding_safety_risk_budget"],0)
                self.assertLessEqual(summary["maximum_certified_probe_risk_bound_observed"],0.05+1e-12)


    def test_validator_common_cause_marks_unsafe_worlds_as_certified(self):
        ep=_make_episode(random.Random(303),common_shock_rate=0.0,
                         false_certificate_rate=0.0,
                         validation_false_certificate_rate=0.0,
                         validator_common_shock_rate=1.0,
                         verifier_common_cause_rate=0.0)
        self.assertTrue(ep["validator_common_shock"])
        self.assertTrue(all(p.validated_safe==frozenset(range(ep["n"])) for p in ep["probes"]))
        self.assertTrue(any(len(p.true_safe)<ep["n"] for p in ep["probes"]))

    def test_correlated_verifier_repeats_primary_common_shock(self):
        p=Probe("shared",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        ep=self._episode([p],common=True)
        ep["verifier_common_cause"]=True
        primary=_observe(ep,p,random.Random(1))
        verifier=_observe_independent_verifier(ep,p,random.Random(2),primary)
        self.assertEqual(primary,verifier)
        self.assertNotEqual(primary,p.outcomes[ep["actual"]])

    def test_nominal_risk_aware_policy_can_be_fooled_by_shared_validator_blindspot(self):
        p=Probe("blindspot",("left","right"),frozenset({1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        ep=self._episode([p],actual=0,common=False)
        r=_run(ep,"risk_aware_minimax",2.0,random.Random(4))
        self.assertTrue(r["unsafe_probe"])
        self.assertEqual(r["queries"],1)

    def test_nominal_risk_aware_can_accept_shared_wrong_observation(self):
        p=Probe("same_wrong_answer",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        ep=self._episode([p],actual=0,common=True)
        ep["verifier_common_cause"]=True
        r=_run(ep,"risk_aware_minimax",2.0,random.Random(5))
        self.assertTrue(r["false_identification"])
        self.assertFalse(r["unknown"])

    def test_correlation_aware_policy_rejects_excess_common_cause_bound(self):
        p=Probe("blindspot",("left","right"),frozenset({1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        ep=self._episode([p],actual=0,common=False)
        r=_run(ep,"correlation_aware_minimax",2.0,random.Random(6),
               safety_risk_budget=0.05,validator_common_shock_bound=0.05,
               common_shock_bound=0.15,verifier_common_cause_bound=0.5)
        self.assertEqual(r["queries"],0)
        self.assertFalse(r["unsafe_probe"])
        self.assertTrue(r["unresolved"])

    def test_correlation_aware_policy_can_proceed_under_small_bounded_dependence(self):
        p=Probe("safe_probe",("left","right"),frozenset({0,1}),
                frozenset({0,1}),1.0,0.0,frozenset({0,1}),0.005,0.0)
        ep=self._episode([p],actual=0,common=False)
        r=_run(ep,"correlation_aware_minimax",2.0,random.Random(7),
               safety_risk_budget=0.05,validator_common_shock_bound=0.005,
               common_shock_bound=0.15,verifier_common_cause_bound=0.01)
        self.assertTrue(r["correct"])
        self.assertEqual(r["queries"],1)


    def test_factorial_correlation_sweep_reports_both_robustness_policies(self):
        result=run_correlation_sweep(
            episodes_per_seed=3,seed_count=2,seed_start=23,
            bootstrap_samples=100,
            validator_common_shock_rates=(0.0,0.05),
            verifier_common_cause_rates=(0.0,1.0))
        self.assertEqual(result["protocol"],"factorial_correlated_validator_verifier_common_cause_stress_v1")
        self.assertEqual(len(result["cells"]),4)
        for cell in result["cells"]:
            self.assertIn("risk_aware_minimax",cell["policies"])
            self.assertIn("correlation_aware_minimax",cell["policies"])
            self.assertIn("paired_correlation_aware_minus_risk_aware",cell)


    def test_reported_combined_risk_bound_counts_each_executed_probe_once(self):
        p=Probe("five_way",("a","b","c","d","e"),frozenset(range(5)),
                frozenset(range(5)),1.0,0.0,frozenset(range(5)),0.005,0.005)
        ep={"n":5,"faults":tuple(frozenset({f"fault{i}"}) for i in range(5)),
            "actual":0,"passive":frozenset(range(5)),"probes":(p,),
            "common_shock":False,"verifier_common_cause":False}
        r=_run(ep,"correlation_aware_minimax",2.0,random.Random(1),
               safety_risk_budget=0.05,validator_common_shock_bound=0.0,
               common_shock_bound=0.0,verifier_common_cause_bound=0.0)
        self.assertEqual(r["queries"],1)
        self.assertLessEqual(r["max_certified_probe_risk_bound"],0.05)
    def test_generator_contains_multiple_fault_worlds_and_no_anchor(self):
        ep=_make_episode(random.Random(99),common_shock_rate=.2,
                         false_certificate_rate=.1)
        self.assertTrue(all(1<=len(fs)<=3 for fs in ep["faults"]))
        self.assertTrue(all(not p.name.startswith("certified_anchor") for p in ep["probes"]))

if __name__=="__main__": unittest.main()
