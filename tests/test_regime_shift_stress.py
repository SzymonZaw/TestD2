import unittest
from multiagent_ai.regime_shift_stress import episode, fit, run, matched_coverage_analysis
import random

class RegimeShiftStressTests(unittest.TestCase):
    def test_partial_labels_below_threshold_return_unknown(self):
        rows=[[None, 1, None] for _ in range(120)]
        self.assertEqual(fit(rows,3)["status"],"UNKNOWN")

    def test_partial_labels_sufficient_can_calibrate(self):
        rng=random.Random(3)
        rows=[[int(rng.random()<.8) for _ in range(4)] for _ in range(500)]
        self.assertEqual(fit(rows,4)["status"],"ESTIMATED")

    def test_noisy_derived_copy_has_shared_root(self):
        rng=random.Random(9)
        ep=episode(rng,regime="independent",reliabilities=(.9,.85,.8,.75,.9),
            rho=0,derived_noise=.125,idx=1)
        self.assertEqual(ep.root_ids[0],ep.root_ids[-1])

    def test_shift_experiment_reports_paired_intervals_and_unknown_policy(self):
        d=run(seeds=(1,2),n_cal=200,n_test=100,label_fraction=.9,rho=.8)
        self.assertEqual(d["protocol"],"independent_calibration_to_overlap_shift_v1")
        self.assertEqual(len(d["results"]),8)
        self.assertEqual(len(d["matched_coverage_analysis"]),16)
        matched=[x for x in d["matched_coverage_analysis"] if x["method"]=="paired_naive_minus_calibrated"]
        self.assertTrue(all("paired_bootstrap_ci95" in x for x in matched))
        self.assertIn("paired_bootstrap_ci95",d["paired_differences"]["overlap"])
        conservative=[x for x in d["results"] if x["method"]=="conservative"]
        self.assertTrue(all(x["coverage"]==0 and x["unknown_rate"]==1 for x in conservative))

    def test_matched_coverage_reports_unknown_when_calibration_is_insufficient(self):
        rows=matched_coverage_analysis(seeds=(5,),n_cal=20,n_test=20,label_fraction=.5,
            target_coverages=(.5,),bootstrap_reps=20)
        unknown=[x for x in rows if x["method"]=="paired_naive_minus_calibrated"]
        self.assertTrue(all(x["status"]=="NOT_COMPARABLE_CALIBRATION_UNKNOWN" for x in unknown))

    def test_repeatable(self):
        a=run(seeds=(4,),n_cal=120,n_test=80)
        b=run(seeds=(4,),n_cal=120,n_test=80)
        self.assertEqual(a,b)

if __name__=="__main__":unittest.main()
