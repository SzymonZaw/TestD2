import unittest
from types import MappingProxyType
from dataclasses import dataclass

from scripts.run_mujoco_smolvla_proposals import validate_mujoco_input_features


@dataclass
class Feature:
    type: str
    shape: tuple[int, ...]


class MujocoSmolVLAFeatureGateTests(unittest.TestCase):
    def test_accepts_exact_two_dimensional_state_and_visual_input(self):
        state, visual, empty = validate_mujoco_input_features({
            "observation.state": Feature("STATE", (2,)),
            "observation.images.top": Feature("VISUAL", (3, 224, 224)),
            "observation.images.wrist": Feature("VISUAL", (3, 224, 224)),
        })
        self.assertEqual(state, "observation.state")
        self.assertEqual(visual, "observation.images.top")
        self.assertEqual(empty, 1)

    def test_accepts_read_only_mapping_feature_schema(self):
        state, visual, empty = validate_mujoco_input_features(MappingProxyType({
            "observation.state": Feature("STATE", (2,)),
            "observation.images.top": Feature("VISUAL", (3, 224, 224)),
        }))
        self.assertEqual((state, visual, empty), (
            "observation.state", "observation.images.top", 0
        ))

    def test_rejects_robot_state_shape_mismatch_without_padding(self):
        with self.assertRaisesRegex(ValueError, "No padding, truncation"):
            validate_mujoco_input_features({
                "observation.state": Feature("STATE", (6,)),
                "observation.images.top": Feature("VISUAL", (3, 224, 224)),
            })

    def test_rejects_missing_visual_feature(self):
        with self.assertRaisesRegex(ValueError, "no visual input"):
            validate_mujoco_input_features({
                "observation.state": Feature("STATE", (2,)),
            })

    def test_rejects_ambiguous_multiple_state_features(self):
        with self.assertRaisesRegex(ValueError, "exactly one state"):
            validate_mujoco_input_features({
                "observation.state": Feature("STATE", (2,)),
                "other_state": Feature("STATE", (2,)),
                "observation.images.top": Feature("VISUAL", (3, 224, 224)),
            })


if __name__ == "__main__":
    unittest.main()
