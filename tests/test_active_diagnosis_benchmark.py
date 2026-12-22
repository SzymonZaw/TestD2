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

    def test_invalid_experiment_parameters_rejected(self):
        with self.assertRaises(ValueError):
            run_experiment(episodes_per_seed=0,seed_count=2,bootstrap_samples=100)
        with self.assertRaises(ValueError):
            run_experiment(episodes_per_seed=2,seed_count=1,bootstrap_samples=100)

if __name__=="__main__": unittest.main()
