import random
import unittest

from multiagent_ai.provenance_diverse_diagnosis import (
    POLICIES, _choose, make_episode, run_episode, run_sweep,
)


class ProvenanceDiverseDiagnosisTests(unittest.TestCase):
    def test_provenance_diverse_requires_two_distinct_unused_roots(self):
        p = {
            "name": "same_root", "outcomes": ("a", "b"),
            "declared_safe": frozenset({0, 1}),
            "validated_safe": frozenset({0, 1}),
            "true_safe": frozenset({0, 1}),
            "groups": (1, 1, 2), "observed": ("a", "a", "a"),
            "cost_per_channel": 0.5,
        }
        q = dict(p, name="distinct_roots", groups=(1, 2, 3))
        selected = _choose((p, q), frozenset({0, 1}), frozenset(),
                           frozenset(), "provenance_diverse",
                           spent=0, budget=12, risk_budget=.05,
                           bounds={"global": .001, "group": .05,
                                   "validator": .001, "validation_flip": .001,
                                   "channel_noise": .001})
        self.assertEqual(selected["name"], "distinct_roots")
        selected_after_use = _choose((q,), frozenset({0, 1}), frozenset(),
                                     frozenset({1}), "provenance_diverse",
                                     spent=0, budget=12, risk_budget=.05,
                                     bounds={"global": .001, "group": .05,
                                             "validator": .001, "validation_flip": .001,
                                             "channel_noise": .001})
        self.assertIsNone(selected_after_use)

    def test_high_global_common_cause_bound_forces_abstention(self):
        ep = make_episode(random.Random(11), global_shock_rate=0,
                          group_shock_rate=.05, validator_shock_rate=0)
        result = run_episode(ep, "provenance_diverse", risk_budget=.05,
            bounds={"global": .08, "group": .05, "validator": .001,
                    "validation_flip": .001, "channel_noise": .001})
        self.assertEqual(result["queries"], 0)
        self.assertEqual(result["query_cost"], 0)

    def test_provenance_diverse_uses_two_distinct_channels_not_the_third(self):
        worlds = (frozenset({"retrieval"}), frozenset({"truncation"}))
        probe = {
            "name": "two_root_probe", "outcomes": ("x", "y"),
            "true_safe": frozenset({0, 1}), "declared_safe": frozenset({0, 1}),
            "validated_safe": frozenset({0, 1}), "groups": (0, 1, 2),
            "observed": ("x", "x", "y"), "cost_per_channel": .5,
        }
        ep = {"worlds": worlds, "actual": 0, "initial": frozenset({0, 1}),
              "probes": (probe,), "global_shock": False,
              "group_shocks": (False,) * 8, "validator_shock": False}
        result = run_episode(ep, "provenance_diverse", bounds={
            "global": .001, "group": .01, "validator": .001,
            "validation_flip": .001, "channel_noise": .001})
        self.assertTrue(result["correct"])
        self.assertEqual(result["query_cost"], 1.0)

    def test_disagreement_preserves_hypotheses_and_uses_fresh_roots(self):
        worlds = (frozenset({"retrieval"}), frozenset({"truncation"}))
        first = {
            "name": "a_disagree", "outcomes": ("a", "b"),
            "true_safe": frozenset({0, 1}), "declared_safe": frozenset({0, 1}),
            "validated_safe": frozenset({0, 1}), "groups": (0, 1, 2),
            "observed": ("a", "b", "b"), "cost_per_channel": .5,
        }
        second = {
            "name": "b_consensus", "outcomes": ("x", "y"),
            "true_safe": frozenset({0, 1}), "declared_safe": frozenset({0, 1}),
            "validated_safe": frozenset({0, 1}), "groups": (3, 4, 5),
            "observed": ("x", "x", "x"), "cost_per_channel": .5,
        }
        ep = {"worlds": worlds, "actual": 0, "initial": frozenset({0, 1}),
              "probes": (first, second), "global_shock": False,
              "group_shocks": (False,) * 8, "validator_shock": False}
        result = run_episode(ep, "provenance_diverse", bounds={
            "global": .001, "group": .01, "validator": .001,
            "validation_flip": .001, "channel_noise": .001})
        self.assertEqual(result["queries"], 2)
        self.assertTrue(result["correct"])
        self.assertFalse(result["unknown"])

    def test_provenance_risk_bound_accumulates_across_adaptive_queries(self):
        worlds = tuple(frozenset({f"fault_{i}"}) for i in range(4))
        first = {
            "name": "first_split", "outcomes": ("a", "a", "b", "b"),
            "true_safe": frozenset(range(4)), "declared_safe": frozenset(range(4)),
            "validated_safe": frozenset(range(4)), "groups": (0, 1, 2),
            "observed": ("a", "a", "z"), "cost_per_channel": .5,
        }
        second = {
            "name": "second_split", "outcomes": ("x", "y", "x", "y"),
            "true_safe": frozenset(range(4)), "declared_safe": frozenset(range(4)),
            "validated_safe": frozenset(range(4)), "groups": (3, 4, 5),
            "observed": ("x", "x", "z"), "cost_per_channel": .5,
        }
        ep = {"worlds": worlds, "actual": 0, "initial": frozenset(range(4)),
              "probes": (first, second), "global_shock": False,
              "group_shocks": (False,) * 8, "validator_shock": False}
        result = run_episode(ep, "provenance_diverse", bounds={
            "global": .001, "group": .05, "validator": .001,
            "validation_flip": .001, "channel_noise": .001})
        self.assertTrue(result["correct"])
        self.assertEqual(result["queries"], 2)
        self.assertAlmostEqual(result["risk_bound"], .011202)

    def test_oracle_never_executes_an_unsafe_probe(self):
        for seed in range(20):
            ep = make_episode(random.Random(seed), global_shock_rate=.1,
                              group_shock_rate=.1, validator_shock_rate=.2)
            result = run_episode(ep, "oracle")
            self.assertFalse(result["unsafe_probe"])

    def test_sweep_has_all_policies_and_factorial_cells(self):
        result = run_sweep(episodes_per_seed=5, seed_count=2,
                           global_rates=(0, .05), group_rates=(.05, .15))
        self.assertEqual(result["protocol"], "provenance_diverse_active_diagnosis_sweep_v1")
        self.assertEqual(result["total_episodes_per_cell"], 10)
        self.assertEqual(len(result["cells"]), 4)
        for cell in result["cells"]:
            self.assertEqual(set(cell["policies"]), set(POLICIES))
            self.assertIn("provenance_diverse_minus_nominal_correct_rate", cell)
            self.assertIn("matched_realized_cost_strata", cell)
            self.assertEqual(set(cell["matched_realized_cost_strata"]), set(POLICIES))
            for policy in ("correlation_aware", "provenance_diverse"):
                self.assertEqual(cell["policies"][policy]["episodes_over_risk_budget"], 0)

    def test_generator_has_three_channels_and_eight_reused_root_groups(self):
        ep = make_episode(random.Random(77), global_shock_rate=0,
                          group_shock_rate=.2, validator_shock_rate=0)
        for probe in ep["probes"]:
            self.assertEqual(len(probe["groups"]), 3)
            self.assertTrue(all(0 <= g < 8 for g in probe["groups"]))
        self.assertEqual(len(ep["group_shocks"]), 8)


if __name__ == "__main__":
    unittest.main()
