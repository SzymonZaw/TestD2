import unittest

from multiagent_ai.m17_7_identifiability import (
    BitsetIndex,
    Observation,
    WorldUniverse,
    adaptive_policy,
    classify_enumeration,
    enumerate_compatible,
    make_scenarios,
)


class M177Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.universe = WorldUniverse()
        cls.bitsets = BitsetIndex(cls.universe)

    def test_world_count(self):
        self.assertEqual(self.universe.size, 216000)

    def test_enumerator_matches_bitset(self):
        for _, observation in make_scenarios(
            self.universe, count=5, seed=17
        ):
            self.assertEqual(
                classify_enumeration(self.universe, observation),
                self.bitsets.classify(observation),
            )

    def test_missing_provenance_is_supported(self):
        observation = Observation(
            int(self.universe.base[0]), (-1, -1, -1)
        )
        self.assertEqual(
            classify_enumeration(self.universe, observation),
            self.bitsets.classify(observation),
        )

    def test_one_false_provenance_bit_is_supported(self):
        true_world = 12345
        observation = self.universe.observation_for_world(
            true_world, flip=1
        )
        self.assertIn(
            true_world,
            enumerate_compatible(self.universe, observation),
        )

    def test_adaptive_queries_preserve_true_world(self):
        true_world = 54321
        observation = self.universe.observation_for_world(
            true_world, missing=(2,)
        )
        outcomes, result = adaptive_policy(
            self.universe, observation, true_world, budget=3
        )
        self.assertLessEqual(len(outcomes), 3)
        self.assertGreater(result.compatible_worlds, 0)


if __name__ == "__main__":
    unittest.main()
