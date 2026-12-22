import unittest
from multiagent_ai.hypothesis_set_safety import (
    World, HypothesisSetModel, example_model, exhaustive_validate
)

class HypothesisSetSafetyTests(unittest.TestCase):
    def test_distinct_roots_do_not_exclude_hidden_common_cause(self):
        model=example_model()
        d=model.diagnose(("answer=42","trace=partial"))
        self.assertEqual(d.status,"AMBIGUOUS")
        self.assertIn("latent_common_cause",d.possible_dependency_classes)

    def test_robust_action_is_intersection_over_all_worlds(self):
        model=example_model()
        d=model.decide(("answer=42","trace=partial"))
        self.assertEqual(d.status,"NO_COMMON_SAFE_ACTION")
        self.assertEqual(d.robust_actions,())


    def test_nonempty_intersection_certifies_only_common_action(self):
        worlds=(
            World("a",frozenset({"f"}),"s1",("o",),True,("r1",),None,frozenset({"safe","local-a"})),
            World("b",frozenset({"g"}),"s2",("o",),True,("r2",),"latent",frozenset({"safe","local-b"})),
        )
        decision=HypothesisSetModel(worlds,complete=True).decide(("o",))
        self.assertEqual(decision.status,"CERTIFIED")
        self.assertEqual(decision.robust_actions,("safe",))

    def test_no_common_action_is_not_relabelled_hold(self):
        model=example_model()
        d=model.decide(("answer=42","trace=partial"))
        self.assertEqual(d.status,"NO_COMMON_SAFE_ACTION")
        self.assertNotIn("hold",d.robust_actions)

    def test_incomplete_hypothesis_set_returns_unknown(self):
        model=example_model(complete=False)
        self.assertEqual(model.diagnose(("answer=42","trace=partial")).status,"UNKNOWN")
        self.assertEqual(model.decide(("answer=42","trace=partial")).status,"UNKNOWN")

    def test_untrusted_or_unmatched_observation_returns_unknown(self):
        model=example_model()
        self.assertEqual(model.diagnose(("answer=42","trace=partial"),trusted=False).status,"UNKNOWN")
        self.assertEqual(model.decide(("other",)).status,"UNKNOWN")

    def test_identification_only_when_fault_set_unique_and_model_complete(self):
        worlds=(
            World("w1",frozenset({"f"}),"s1",("o",),True,("r1",),None,frozenset({"a"})),
            World("w2",frozenset({"f"}),"s2",("o",),True,("r2",),None,frozenset({"a","b"})),
        )
        self.assertEqual(HypothesisSetModel(worlds,complete=True).diagnose(("o",)).status,"IDENTIFIED")
        worlds2=worlds+(World("w3",frozenset({"g"}),"s3",("o",),True,("r3",),None,frozenset({"a"})),)
        self.assertEqual(HypothesisSetModel(worlds2,complete=True).diagnose(("o",)).status,"AMBIGUOUS")

    def test_exhaustive_validation(self):
        self.assertTrue(exhaustive_validate(example_model())["passed"])

if __name__=="__main__": unittest.main()
