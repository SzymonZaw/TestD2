import unittest

from multiagent_ai.finite_model import (
    FiniteWorkflow,
    ObservationTrace,
    Transition,
    example_models,
    exhaustive_check,
)


class FiniteWorkflowTests(unittest.TestCase):
    def test_exact_horizon_history_enumeration(self):
        model = FiniteWorkflow(
            ("s0",),
            (
                Transition("s0", "a", "s1", "x", frozenset({"f1"})),
                Transition("s0", "b", "s2", "y", frozenset({"f2"})),
                Transition("s1", "c", "s3", None),
                Transition("s2", "c", "s4", None),
            ),
            ("s3", "s4"),
        )
        histories = model.enumerate_histories(2)
        self.assertEqual(len(histories), 2)
        self.assertEqual({h.observations for h in histories}, {("x",), ("y",)})
        self.assertEqual({h.fault_set for h in histories},
                         {frozenset({"f1"}), frozenset({"f2"})})

    def test_same_observation_different_faults_is_ambiguous(self):
        model, _ = example_models()
        result = model.diagnose(1, ObservationTrace(("same-trace",)))
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual(
            set(result.possible_fault_sets),
            {("agent_fault",), ("source_fault",)},
        )

    def test_same_observation_same_fault_set_is_identified(self):
        model = FiniteWorkflow(
            ("start",),
            (
                Transition("start", "inspect-a", "a", "same", frozenset({"f"})),
                Transition("start", "inspect-b", "b", "same", frozenset({"f"})),
            ),
            ("a", "b"),
        )
        result = model.diagnose(1, ObservationTrace(("same",)))
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.possible_fault_sets, (("f",),))

    def test_no_matching_history_is_unknown(self):
        model, _ = example_models()
        self.assertEqual(
            model.diagnose(1, ObservationTrace(("not-in-model",))).status,
            "UNKNOWN",
        )

    def test_untrusted_observation_is_unknown(self):
        model, _ = example_models()
        self.assertEqual(
            model.diagnose(1, ObservationTrace(("same-trace",), trusted=False)).status,
            "UNKNOWN",
        )

    def test_unobservable_transition_is_not_a_telemetry_fault(self):
        model = FiniteWorkflow(
            ("s0",),
            (Transition("s0", "silent", "s1", None, frozenset({"hidden-fault"})),),
            ("s1",),
        )
        result = model.diagnose(1, ObservationTrace(()))
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.possible_fault_sets, (("hidden-fault",),))

    def test_robust_action_is_intersection_over_compatible_states(self):
        model = FiniteWorkflow(
            ("start",),
            (
                Transition("start", "inspect", "a", "ambiguous"),
                Transition("start", "inspect", "b", "ambiguous"),
                Transition("a", "common", "safe-a", "done"),
                Transition("a", "unsafe-b", "unsafe", "bad"),
                Transition("b", "common", "safe-b", "done"),
                Transition("b", "unsafe-b", "unsafe", "bad"),
            ),
            ("safe-a", "safe-b"),
        )
        histories = model.compatible_histories(1, ObservationTrace(("ambiguous",)))
        self.assertEqual(model.robust_safe_actions(histories), frozenset({"common"}))

    def test_no_common_safe_action_and_hold_is_not_assumed_safe(self):
        _, model = example_models()
        histories = model.compatible_histories(1, ObservationTrace(("uncertain",)))
        self.assertEqual(len(histories), 2)
        self.assertEqual(model.safe_actions_for_state("state-a"), frozenset({"recover-a"}))
        self.assertEqual(model.safe_actions_for_state("state-b"), frozenset({"recover-b"}))
        self.assertEqual(model.robust_safe_actions(histories), frozenset())
        self.assertNotIn("hold", model.robust_safe_actions(histories))

    def test_untrusted_observation_has_no_recovery_action(self):
        _, model = example_models()
        self.assertEqual(
            model.robust_safe_actions_for_observation(
                1, ObservationTrace(("uncertain",), trusted=False)
            ),
            frozenset(),
        )

    def test_exhaustive_proposition_checks(self):
        diagnosis_model, _ = example_models()
        report = exhaustive_check(diagnosis_model, horizon=2)
        self.assertTrue(report.propositions_passed)
        self.assertGreater(report.histories_checked, 0)
        self.assertGreater(report.ambiguous_classes, 0)

    def test_exhaustive_check_covers_untrusted_histories(self):
        model = FiniteWorkflow(
            ("s0",),
            (
                Transition("s0", "a", "s1", "x", frozenset({"f1"}), trusted=False),
                Transition("s0", "b", "s2", "x", frozenset({"f2"}), trusted=True),
            ),
            ("s1", "s2"),
        )
        report = exhaustive_check(model, 1)
        self.assertTrue(report.propositions_passed)
        self.assertEqual(report.unknown_classes, 1)


if __name__ == "__main__":
    unittest.main()
