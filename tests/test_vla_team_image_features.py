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


    def test_explicit_layout_disambiguates_chw_when_width_is_three(self):
        class ArrayLike:
            shape = (3, 2, 3)

            def tolist(self):
                return [
                    [[1.0, 0.0, 0.5], [0.0, 1.0, 0.5]],
                    [[0.0, 1.0, 0.5], [1.0, 0.0, 0.5]],
                    [[0.5, 0.5, 0.5], [0.25, 0.25, 0.25]],
                ]

        chw = ArrayLike()
        hwc = [
            [[1.0, 0.0, 0.5], [0.0, 1.0, 0.5], [0.5, 0.5, 0.5]],
            [[0.0, 1.0, 0.5], [1.0, 0.0, 0.5], [0.25, 0.25, 0.25]],
        ]
        extractor = RGBImageFeatureExtractor(grid_size=1)
        self.assertEqual(extractor.extract(chw, layout="CHW"), extractor.extract(hwc))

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


    def test_temporal_monitor_scores_consecutive_rgb_frames(self):
        from vla_team.feature_temporal import (
            TemporalPerceptionSample, fit_temporal_perception_profile,
        )
        from vla_team.image_features import TemporalImagePerceptionMonitor

        extractor = RGBImageFeatureExtractor(grid_size=1)
        frames = [
            ("train-a", 1, (20, 30, 40), (19, 29, 39)),
            ("train-a", 2, (21, 31, 41), (20, 30, 40)),
            ("train-b", 1, (19, 29, 39), (20, 30, 40)),
            ("train-b", 2, (20, 30, 40), (19, 29, 39)),
        ]
        rows = []
        for episode, step, current, previous in frames:
            cur = extractor.extract_cameras({"top": solid(2, 2, current)})
            prev = extractor.extract_cameras({"top": solid(2, 2, previous)})
            rows.append(TemporalPerceptionSample(
                episode, "robot-1", step, cur.features, prev.features
            ))
        profile = fit_temporal_perception_profile(
            rows, feature_extractor_id=cur.feature_extractor_id
        )
        monitor = TemporalImagePerceptionMonitor(extractor, profile)
        self.assertIsNone(monitor.score_frame(
            episode_id="online", robot_id="robot-1", step_index=0,
            cameras={"top": solid(2, 2, (20, 30, 40))},
        ))
        score = monitor.score_frame(
            episode_id="online", robot_id="robot-1", step_index=1,
            cameras={"top": solid(2, 2, (21, 31, 41))},
        )
        self.assertIsNotNone(score)
        self.assertEqual(score.step_index, 1)
        with self.assertRaises(ValueError):
            monitor.score_frame(
                episode_id="online", robot_id="robot-1", step_index=3,
                cameras={"top": solid(2, 2, (22, 32, 42))},
            )


if __name__ == "__main__":
    unittest.main()
