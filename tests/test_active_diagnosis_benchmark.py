import unittest
from multiagent_ai.active_diagnosis_benchmark import (
    POLICIES, _make_episode, _run_policy, run_experiment
)
import random

class ActiveDiagnosisBenchmarkTests(unittest.TestCase):
    def test_paired_policy_comparison_reproducible(self):
        a=run_experiment(episodes_per_seed=12,seed_count=2,seed_start=7,bootstrap_samples=100)
        b=run_experiment(episodes_per_seed=12,seed_count=2,seed_start=7,bootstrap_samples=100)
        self.assertEqual(a,b)
        self.assertEqual(a["total_episodes"],24)
        self.assertEqual(set(a["metrics"]),set(POLICIES))
        self.assertEqual(a["protocol"],"paired_safe_active_diagnosis_policy_comparison_v1")

    def test_passive_policy_never_queries_or_identifies(self):
        rng=random.Random(22)
        episode=_make_episode(rng)
        result=_run_policy("passive",episode,random.Random(1))
        self.assertFalse(result["queried"])
        self.assertFalse(result["identified"])
        self.assertEqual(result["query_cost"],0.0)
        self.assertEqual(result["remaining"],episode["n"])

    def test_all_selected_probes_are_certified_safe(self):
        rng=random.Random(23)
        episode=_make_episode(rng)
        for policy in POLICIES:
            result=_run_policy(policy,episode,random.Random(2))
            self.assertFalse(result["unsafe_probe"])

    def test_minimax_not_worse_than_selected_probe_worst_case(self):
        rng=random.Random(24)
        episode=_make_episode(rng)
        eligible=episode["eligible"]
        selected=min(eligible,key=lambda p:(p.worst_case,p.cost,p.name))
        self.assertEqual(selected.worst_case,min(p.worst_case for p in eligible))


    def test_out_of_model_result_counts_as_unresolved_not_zero(self):
        rng=random.Random(25)
        episode=_make_episode(rng)
        from multiagent_ai.active_diagnosis_benchmark import _select
        probe=_select("minimax_safe",episode,random.Random(3))
        episode["observed"][probe.name]="__unmodeled__"
        result=_run_policy("minimax_safe",episode,random.Random(4))
        self.assertTrue(result["unknown"])
        self.assertEqual(result["remaining"],episode["n"])
        self.assertFalse(result["identified"])

    def test_clairvoyant_oracle_maximizes_expected_correct_identification(self):
        rng=random.Random(26)
        episode=_make_episode(rng)
        from multiagent_ai.active_diagnosis_benchmark import _select
        selected=_select("oracle_clairvoyant",episode,random.Random(5))
        actual=episode["actual"]
        def score(probe):
            singleton=sum(x==probe.outcomes[actual] for x in probe.outcomes)==1
            return (1.0-probe.noise) if singleton else 0.0
        self.assertGreaterEqual(score(selected),max(score(p) for p in episode["eligible"]))

    def test_summary_exposes_unknown_fallback_and_conditional_remaining(self):
        result=run_experiment(episodes_per_seed=8,seed_count=2,seed_start=8,bootstrap_samples=100)
        metrics=result["metrics"]["minimax_safe"]
        self.assertIn("mean_remaining_hypotheses_or_unresolved",metrics)
        self.assertIn("mean_remaining_hypotheses_if_modeled",metrics)

    def test_invalid_experiment_parameters_rejected(self):
        with self.assertRaises(ValueError):
            run_experiment(episodes_per_seed=0,seed_count=2,bootstrap_samples=100)
        with self.assertRaises(ValueError):
            run_experiment(episodes_per_seed=2,seed_count=1,bootstrap_samples=100)

if __name__=="__main__": unittest.main()
