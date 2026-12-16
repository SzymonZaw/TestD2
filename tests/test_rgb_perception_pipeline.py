import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from vla_team.rgb_perception_pipeline import (
    CAPTURE_SCHEMA_VERSION,
    RedMarkerDetector,
    run_rgb_perception_pipeline,
)


class RGBPerceptionPipelineTests(unittest.TestCase):
    robot_ids = ("robot-1", "robot-2")

    def _frame(self, root, robot, step, red):
        path = root / "frames" / robot / f"{step}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        image = Image.new("RGB", (20, 20), (0, 0, 0))
        if red:
            for x in range(5, 15):
                for y in range(5, 15):
                    image.putpixel((x, y), (255, 0, 0))
        image.save(path)
        return path

    def _record(self, root, step, red=(False, True), sensor=(True, True)):
        robots = {}
        for index, robot in enumerate(self.robot_ids):
            path = self._frame(root, robot, step, red[index])
            robots[robot] = {
                "camera": {
                    "origin": "physical",
                    "camera_id": f"cam-{robot}",
                    "frame_ref": str(path.relative_to(root)),
                    "timestamp_s": float(step) + index * 0.001,
                },
                "independent_sensor": {
                    "origin": "physical",
                    "sensor_type": "lidar",
                    "sensor_id": f"lidar-{robot}",
                    "sample_ref": f"sample-{robot}-{step}",
                    "timestamp_s": float(step) + index * 0.001,
                    "hazard_detected": sensor[index],
                },
            }
        return {
            "schema_version": CAPTURE_SCHEMA_VERSION,
            "episode_id": "rgb-episode-1",
            "step_index": step,
            "timestamp_s": float(step),
            "robots": robots,
        }

    def test_decodes_rgb_detects_red_and_localizes_persistent_camera_miss(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = [self._record(root, step) for step in range(3)]
            result = run_rgb_perception_pipeline(
                records, self.robot_ids, root, minimum_persistent_steps=3,
            )
            final = result["diagnosis"]["diagnoses"][-1]
            self.assertEqual(final["diagnosis_status"], "identified")
            self.assertEqual(final["candidate_faulty_robots"], ["robot-1"])
            self.assertEqual(result["frame_verification"]["frames_verified"], 6)
            self.assertEqual(len(result["temporal_features"]), 3)
            self.assertIsNone(result["temporal_features"][0]["robots"]["robot-1"]["temporal_feature_delta_l1"])
            self.assertIsNotNone(result["temporal_features"][1]["robots"]["robot-1"]["temporal_feature_delta_l1"])

    def test_shared_camera_miss_is_ambiguous(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = [self._record(root, step, red=(False, False)) for step in range(3)]
            result = run_rgb_perception_pipeline(records, self.robot_ids, root)
            self.assertEqual(result["diagnosis"]["diagnoses"][-1]["diagnosis_status"], "ambiguous")

    def test_non_red_frames_are_not_semantically_classified_as_hazard(self):
        detector = RedMarkerDetector(minimum_fraction=0.01)
        image = Image.new("RGB", (10, 10), (0, 0, 255))
        self.assertEqual(detector.detect(image), 0.0)

    def test_invalid_frame_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = self._record(root, 0)
            path = root / record["robots"]["robot-1"]["camera"]["frame_ref"]
            path.write_bytes(b"not an image")
            with self.assertRaisesRegex(ValueError, "cannot decode RGB frame"):
                run_rgb_perception_pipeline([record], self.robot_ids, root)

    def test_simulation_origin_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = self._record(root, 0)
            record["robots"]["robot-1"]["camera"]["origin"] = "simulation"
            with self.assertRaisesRegex(ValueError, "physical-origin"):
                run_rgb_perception_pipeline([record], self.robot_ids, root)

    def test_detector_calibration_provenance_is_in_pipeline_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = self._record(root, 0)
            calibration_id = "sha256:" + "a" * 64
            result = run_rgb_perception_pipeline(
                [record], self.robot_ids, root,
                detector=RedMarkerDetector(calibration_id=calibration_id),
            )
        self.assertEqual(result["detector"]["calibration_id"], calibration_id)

    def test_invalid_marker_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            RedMarkerDetector(minimum_fraction=1.5)


if __name__ == "__main__":
    unittest.main()
