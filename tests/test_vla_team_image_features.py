import unittest

from vla_team.image_features import RGBImageFeatureExtractor


def solid(height, width, rgb):
    return [[tuple(rgb) for _ in range(width)] for _ in range(height)]


class RGBImageFeatureExtractorTests(unittest.TestCase):
    def test_extracts_fixed_length_normalized_rgb_descriptor(self):
        extractor = RGBImageFeatureExtractor(grid_size=2)
        features = extractor.extract(solid(4, 4, (255, 0, 128)))
        self.assertEqual(len(features), 18)
        self.assertAlmostEqual(features[0], 1.0)
        self.assertAlmostEqual(features[1], 0.0)
        self.assertAlmostEqual(features[2], 128 / 255)
        self.assertTrue(all(abs(value) < 1e-12 for value in features[3:6]))
        self.assertEqual(features[6:9], (1.0, 0.0, 128 / 255))

    def test_hwc_and_chw_inputs_match(self):
        extractor = RGBImageFeatureExtractor(grid_size=2)
        hwc = [[[1.0, 0.0, 0.5], [0.0, 1.0, 0.5]],
               [[0.5, 0.5, 0.5], [1.0, 1.0, 1.0]]]
        chw = [
            [[1.0, 0.0], [0.5, 1.0]],
            [[0.0, 1.0], [0.5, 1.0]],
            [[0.5, 0.5], [0.5, 1.0]],
        ]
        self.assertEqual(extractor.extract(hwc), extractor.extract(chw))

    def test_camera_order_is_deterministic_and_camera_ids_are_pinned(self):
        extractor = RGBImageFeatureExtractor(grid_size=1)
        a, b = solid(2, 2, (255, 0, 0)), solid(2, 2, (0, 0, 255))
        left = extractor.extract_cameras({"wrist": b, "top": a})
        right = extractor.extract_cameras({"top": a, "wrist": b})
        self.assertEqual(left, right)
        self.assertEqual(left.camera_ids, ("top", "wrist"))
        self.assertIn("cameras=top,wrist", left.feature_extractor_id)

    def test_rejects_bad_pixels_shapes_and_camera_mapping(self):
        extractor = RGBImageFeatureExtractor()
        with self.assertRaises(ValueError):
            extractor.extract([])
        with self.assertRaises(ValueError):
            extractor.extract([[(float("nan"), 0, 0)]])
        with self.assertRaises(ValueError):
            extractor.extract([[(256, 0, 0)]])
        with self.assertRaises(ValueError):
            extractor.extract_cameras({})


if __name__ == "__main__":
    unittest.main()
