import random
import unittest
from multiagent_ai.correlated_evidence_advanced import (
    REGIMES, METHODS, fit_estimator, generate_episode, run_repeated_experiment,
)
from multiagent_ai.rag_trace_adapter import assess_rag_trace

class CalibratedDependenceTests(unittest.TestCase):
    def test_insufficient_calibration_is_unknown(self):
        rows=[generate_episode("independent",agents=5,marginal_accuracy=.8,
            common_cause_strength=.7,rng=random.Random(i),episode_id=i) for i in range(10)]
        self.assertEqual(fit_estimator(rows,agents=5).status,"UNKNOWN")

    def test_shared_root_calibration_detects_high_dependence(self):
        rng=random.Random(10)
        rows=[generate_episode("shared_root",agents=5,marginal_accuracy=.8,
            common_cause_strength=.7,rng=rng,episode_id=i) for i in range(500)]
        estimate=fit_estimator(rows,agents=5)
        self.assertEqual(estimate.status,"ESTIMATED")
        self.assertGreater(estimate.conservative_correlation,.8)

    def test_overlapping_causes_preserve_marginal_accuracy_and_distinct_roots(self):
        rng=random.Random(11)
        rows=[generate_episode("overlapping_causes",agents=5,marginal_accuracy=.8,
            common_cause_strength=.8,rng=rng,episode_id=i) for i in range(5000)]
        for a in range(5):
            rate=sum(x.votes[a]==x.truth for x in rows)/len(rows)
            self.assertAlmostEqual(rate,.8,delta=.04)
        self.assertTrue(all(len(set(x.root_ids))==5 for x in rows))
        self.assertTrue(all(len(x.latent_groups)==2 for x in rows))

    def test_repeated_seed_runner_is_reproducible_with_intervals(self):
        args=dict(seeds=(1,2),calibration_episodes=150,test_episodes=120,bootstrap_samples=100)
        one=run_repeated_experiment(**args); two=run_repeated_experiment(**args)
        self.assertEqual(one,two)
        self.assertEqual(len(one["results"]),len(REGIMES)*len(METHODS))
        for row in one["results"]:
            self.assertLessEqual(*row["unsafe_action_rate_ci95_bootstrap"])

    def test_too_little_calibration_forces_unknown_abstention(self):
        result=run_repeated_experiment(seeds=(3,),calibration_episodes=10,test_episodes=20,
            bootstrap_samples=10,min_calibration=50)
        rows=[x for x in result["results"] if x["method"]=="calibrated_dependency_aware"]
        self.assertTrue(all(x["coverage"]==0 and x["unknown_rate"]==1 for x in rows))

class RAGAdapterTests(unittest.TestCase):
    def test_verified_common_ancestry(self):
        data={"trace_id":"t1","steps":[{"retrievals":[
            {"evidence_id":"e1","canonical_source_id":"doc-A","source_version":"v1","attested":True},
            {"evidence_id":"e2","canonical_source_id":"doc-A","source_version":"v1","attested":True,"derived_from":"e1"}]}]}
        result=assess_rag_trace(data)
        self.assertEqual(result.status,"VERIFIED_LINEAGE")
        self.assertEqual(result.shared_ancestry_groups,(("e1","e2"),))

    def test_missing_metadata_is_partial_not_guessed(self):
        data={"trace_id":"t2","steps":[{"retrievals":[
            {"evidence_id":"e1","canonical_source_id":"doc-A","source_version":"v1","attested":True},
            {"evidence_id":"e2","canonical_source_id":"doc-B","source_version":None,"attested":False}]}]}
        result=assess_rag_trace(data)
        self.assertEqual(result.status,"PARTIAL")
        self.assertEqual(result.unresolved_ids,("e2",))

    def test_repeated_chunks_from_same_canonical_version_share_root(self):
        data={"trace_id":"same-doc","steps":[{"retrievals":[
            {"evidence_id":"chunk-1","canonical_source_id":"doc-A","source_version":"v3","attested":True},
            {"evidence_id":"chunk-2","canonical_source_id":"doc-A","source_version":"v3","attested":True}]}]}
        result=assess_rag_trace(data)
        self.assertEqual(result.status,"VERIFIED_LINEAGE")
        self.assertEqual(result.root_ids,("doc-A@v3",))
        self.assertEqual(result.shared_ancestry_groups,(("chunk-1","chunk-2"),))

    def test_distinct_roots_not_called_independent(self):
        data={"trace_id":"t3","steps":[{"retrievals":[
            {"evidence_id":"e1","canonical_source_id":"doc-A","source_version":"v1","attested":True},
            {"evidence_id":"e2","canonical_source_id":"doc-B","source_version":"v1","attested":True}]}]}
        result=assess_rag_trace(data)
        self.assertEqual(result.status,"VERIFIED_LINEAGE")
        self.assertEqual(len(result.root_ids),2)
        self.assertTrue(any("do not prove statistical independence" in x for x in result.warnings))

    def test_unresolved_parent_and_cycle_not_verified(self):
        missing={"steps":[{"retrievals":[{"evidence_id":"e1","canonical_source_id":"d","source_version":"v1","attested":True,"derived_from":"absent"}]}]}
        cycle={"steps":[{"retrievals":[
            {"evidence_id":"e1","canonical_source_id":"d","source_version":"v1","attested":True,"derived_from":"e2"},
            {"evidence_id":"e2","canonical_source_id":"d","source_version":"v1","attested":True,"derived_from":"e1"}]}]}
        self.assertNotEqual(assess_rag_trace(missing).status,"VERIFIED_LINEAGE")
        self.assertNotEqual(assess_rag_trace(cycle).status,"VERIFIED_LINEAGE")

if __name__=="__main__": unittest.main()
