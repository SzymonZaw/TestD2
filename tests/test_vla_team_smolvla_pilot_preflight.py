import unittest

from scripts.smolvla_pilot_preflight import (
    EXPECTED_ACTION_NAMES,
    EXPECTED_CAMERA_KEYS,
    validate_dataset_metadata,
)


def make_metadata():
    features = {
        "observation.images.top": {"shape": [3, 480, 640]},
        "observation.images.wrist": {"shape": [3, 480, 640]},
        "observation.state": {"shape": [6], "names": list(EXPECTED_ACTION_NAMES)},
        "action": {"shape": [6], "names": list(EXPECTED_ACTION_NAMES)},
    }
    stats = {}
    for key in ("observation.state", "action"):
        stats[key] = {
            "min": [-1.0] * 6,
            "max": [1.0] * 6,
            "mean": [0.0] * 6,
            "std": [0.5] * 6,
        }
    return {"features": features}, stats


class SmolVLAPilotPreflightTests(unittest.TestCase):
    def test_accepts_audited_two_camera_six_channel_dataset(self):
        info, stats = make_metadata()
        report = validate_dataset_metadata(info, stats)
        self.assertEqual(set(report["camera_features"]), EXPECTED_CAMERA_KEYS)
        self.assertEqual(report["action_channel_names"], EXPECTED_ACTION_NAMES)

    def test_rejects_missing_camera_feature(self):
        info, stats = make_metadata()
        del info["features"]["observation.images.wrist"]
        with self.assertRaisesRegex(ValueError, "camera features"):
            validate_dataset_metadata(info, stats)

    def test_rejects_wrong_action_channel_order(self):
        info, stats = make_metadata()
        info["features"]["action"]["names"] = list(reversed(EXPECTED_ACTION_NAMES))
        with self.assertRaisesRegex(ValueError, "action channel order"):
            validate_dataset_metadata(info, stats)

    def test_rejects_non_finite_statistics(self):
        info, stats = make_metadata()
        stats["action"]["mean"][2] = float("nan")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            validate_dataset_metadata(info, stats)

    def test_rejects_missing_state_statistics(self):
        info, stats = make_metadata()
        del stats["observation.state"]
        with self.assertRaisesRegex(ValueError, "statistics missing"):
            validate_dataset_metadata(info, stats)


if __name__ == "__main__":
    unittest.main()
