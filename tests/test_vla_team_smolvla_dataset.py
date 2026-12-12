import unittest
from types import SimpleNamespace

from vla_team.smolvla_dataset import build_smolvla_batch


class SmolVLADatasetMappingTests(unittest.TestCase):
    def setUp(self):
        self.features = {
            "observation.images.camera1": SimpleNamespace(type="VISUAL", shape=(3, 256, 256)),
            "observation.state": SimpleNamespace(type="STATE", shape=(6,)),
        }
        self.frame = {
            "observation.images.top": "rgb-frame",
            "observation.state": [0.0] * 6,
            "task": "pick the object",
            "timestamp": 1.0,
        }

    def test_maps_camera_name_and_filters_non_model_metadata(self):
        batch = build_smolvla_batch(
            self.frame, self.features,
            {"observation.images.top": "observation.images.camera1"},
        )
        self.assertEqual(set(batch), {
            "observation.images.camera1", "observation.state", "task"
        })
        self.assertEqual(batch["observation.images.camera1"], "rgb-frame")

    def test_allows_missing_visual_slot_for_model_masking(self):
        features = {
            "observation.images.camera1": SimpleNamespace(type="VISUAL", shape=(3, 256, 256)),
            "observation.images.camera2": SimpleNamespace(type="VISUAL", shape=(3, 256, 256)),
            "observation.images.camera3": SimpleNamespace(type="VISUAL", shape=(3, 256, 256)),
            "observation.state": SimpleNamespace(type="STATE", shape=(6,)),
        }
        frame = {
            "observation.images.top": "top-rgb",
            "observation.images.wrist": "wrist-rgb",
            "observation.state": [0.0] * 6,
            "task": "pick the object",
        }
        batch = build_smolvla_batch(
            frame, features,
            {
                "observation.images.top": "observation.images.camera1",
                "observation.images.wrist": "observation.images.camera2",
            },
        )
        self.assertIn("observation.images.camera1", batch)
        self.assertIn("observation.images.camera2", batch)
        self.assertNotIn("observation.images.camera3", batch)

    def test_rejects_missing_checkpoint_feature(self):
        frame = dict(self.frame)
        frame.pop("observation.state")
        with self.assertRaisesRegex(ValueError, "checkpoint-required"):
            build_smolvla_batch(
                frame, self.features,
                {"observation.images.top": "observation.images.camera1"},
            )

    def test_rejects_duplicate_rename_targets(self):
        with self.assertRaises(ValueError):
            build_smolvla_batch(
                self.frame, self.features,
                {"a": "observation.images.camera1", "b": "observation.images.camera1"},
            )

    def test_requires_task(self):
        frame = dict(self.frame)
        frame.pop("task")
        with self.assertRaisesRegex(ValueError, "task"):
            build_smolvla_batch(frame, self.features, {
                "observation.images.top": "observation.images.camera1"
            })


if __name__ == "__main__":
    unittest.main()
