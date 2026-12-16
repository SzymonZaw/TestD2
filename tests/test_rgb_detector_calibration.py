import hashlib
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from vla_team.rgb_detector_calibration import (
    ANNOTATION_SCHEMA_VERSION,
    SPLIT_SCHEMA_VERSION,
    calibrate_red_marker_detector,
    create_annotation_template,
    validate_annotation,
)


class RGBDetectorCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.annotations = []
        self.episodes = ("train-episode", "calibration-episode", "test-episode")
        for episode_index, episode in enumerate(self.episodes):
            for step, positive in enumerate((False, True)):
                relative = Path("frames") / episode / f"{step}.png"
                path = self.root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                image = Image.new("RGB", (20, 20), (0, 0, 0))
                # Make each encoded image unique across episodes/splits.
                image.putpixel((0, 0), (episode_index + 1, step + 1, 7))
                if positive:
                    for x in range(5, 15):
                        for y in range(5, 15):
                            image.putpixel((x, y), (255, 0, 0))
                image.save(path)
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                label = "positive" if positive else "negative"
                self.annotations.append({
                    "schema_version": ANNOTATION_SCHEMA_VERSION,
                    "sample_id": f"{episode}-{step}",
                    "episode_id": episode,
                    "step_index": step,
                    "timestamp_s": float(step),
                    "robot_id": "robot-1",
                    "camera_id": "camera-1",
                    "capture_origin": "physical",
                    "frame_ref": relative.as_posix(),
                    "frame_sha256": digest,
                    "target_name": "red_marker",
                    "dataset_version": "rgb-marker-dataset-v0.1",
                    "annotation_guideline_version": "red-marker-guidelines-v0.1",
                    "annotator_labels": {"annotator-a": label, "annotator-b": label},
                    "adjudicated_label": label,
                    "adjudicator_id": None,
                })
        self.split = {
            "schema_version": SPLIT_SCHEMA_VERSION,
            "train_episode_ids": ["train-episode"],
            "calibration_episode_ids": ["calibration-episode"],
            "test_episode_ids": ["test-episode"],
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_creates_unlabelled_hash_verified_template_from_physical_capture(self):
        capture = {
            "schema_version": "vla-team-rgb-capture-0.1",
            "episode_id": "physical-session-1",
            "step_index": 0,
            "timestamp_s": 1.0,
            "robots": {},
        }
        for robot in ("robot-1", "robot-2"):
            relative = Path("template") / robot / "frame.png"
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (8, 8), (0, 0, 0)).save(path)
            capture["robots"][robot] = {
                "camera": {
                    "origin": "physical",
                    "camera_id": f"camera-{robot}",
                    "frame_ref": relative.as_posix(),
                    "timestamp_s": 1.001,
                },
                "independent_sensor": {
                    "origin": "physical",
                    "sensor_type": "range",
                    "sensor_id": f"sensor-{robot}",
                    "sample_ref": f"sample-{robot}",
                    "timestamp_s": 1.001,
                    "hazard_detected": True,
                },
            }
        rows = create_annotation_template(
            [capture], ("robot-1", "robot-2"), self.root,
            dataset_version="physical-rgb-v0.1",
            annotation_guideline_version="red-marker-v0.1",
            annotator_ids=("ann-1", "ann-2"),
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["capture_origin"], "physical")
        self.assertEqual(len(rows[0]["frame_sha256"]), 64)
        self.assertEqual(rows[0]["adjudicated_label"], "UNANNOTATED")
        with self.assertRaisesRegex(ValueError, "independent annotator labels"):
            validate_annotation(rows[0])

    def test_calibrates_on_calibration_episodes_and_reports_held_out_test(self):
        result = calibrate_red_marker_detector(
            self.annotations, self.split, self.root,
        )
        self.assertEqual(result["dataset_summary"]["annotated_frames"], 6)
        self.assertEqual(result["selected_threshold"], 0.25)
        self.assertEqual(result["calibration_metrics"]["f1"], 1.0)
        self.assertEqual(result["held_out_test_metrics"]["f1"], 1.0)
        self.assertEqual(result["held_out_test_metrics"]["false_positive_rate"], 0.0)
        self.assertEqual(result["calibration_protocol"]["unit_of_split"], "episode_id")
        self.assertEqual(result["training_split"]["samples_for_future_model_development"], 2)
        self.assertTrue(result["calibration_id"].startswith("sha256:"))
        self.assertEqual(result["dataset_summary"]["dataset_version"], "rgb-marker-dataset-v0.1")
        self.assertEqual(result["dataset_summary"]["annotation_guideline_version"], "red-marker-guidelines-v0.1")
        self.assertEqual(result["dataset_summary"]["label_counts_by_robot"]["robot-1"]["positive"], 3)

    def test_rejects_episode_leakage_between_splits(self):
        split = dict(self.split)
        split["test_episode_ids"] = ["calibration-episode"]
        with self.assertRaisesRegex(ValueError, "episode leakage"):
            calibrate_red_marker_detector(self.annotations, split, self.root)

    def test_rejects_missing_episode_assignment(self):
        split = dict(self.split)
        split["train_episode_ids"] = []
        with self.assertRaisesRegex(ValueError, "train_episode_ids"):
            calibrate_red_marker_detector(self.annotations, split, self.root)

    def test_rejects_excessive_timestamp_skew_within_step(self):
        annotations = [dict(row) for row in self.annotations]
        second_robot = dict(annotations[0])
        second_robot["sample_id"] = "train-episode-robot-2-step-0"
        second_robot["robot_id"] = "robot-2"
        second_robot["camera_id"] = "camera-2"
        second_robot["timestamp_s"] = 0.2
        annotations.append(second_robot)
        with self.assertRaisesRegex(ValueError, "timestamp"):
            calibrate_red_marker_detector(
                annotations, self.split, self.root, max_timestamp_skew_s=0.05,
            )

    def test_rejects_non_physical_annotation_origin(self):
        annotations = [dict(row) for row in self.annotations]
        annotations[0]["capture_origin"] = "simulation"
        with self.assertRaisesRegex(ValueError, "physical-origin"):
            calibrate_red_marker_detector(annotations, self.split, self.root)

    def test_rejects_frame_hash_mismatch(self):
        annotations = [dict(row) for row in self.annotations]
        annotations[0]["frame_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            calibrate_red_marker_detector(annotations, self.split, self.root)

    def test_rejects_duplicate_sample_ids(self):
        annotations = list(self.annotations)
        annotations[1] = dict(annotations[0])
        with self.assertRaisesRegex(ValueError, "duplicate sample_id"):
            calibrate_red_marker_detector(annotations, self.split, self.root)

    def test_rejects_disagreement_without_adjudicator(self):
        row = dict(self.annotations[0])
        row["annotator_labels"] = {"annotator-a": "positive", "annotator-b": "negative"}
        row["adjudicated_label"] = "positive"
        with self.assertRaisesRegex(ValueError, "adjudicator_id"):
            validate_annotation(row)

    def test_accepts_disagreement_with_independent_adjudicator(self):
        row = dict(self.annotations[0])
        row["annotator_labels"] = {"annotator-a": "positive", "annotator-b": "negative"}
        row["adjudicated_label"] = "uncertain"
        row["adjudicator_id"] = "senior-adjudicator"
        validate_annotation(row)

    def test_rejects_uncertain_only_calibration_set(self):
        annotations = [dict(row) for row in self.annotations]
        for row in annotations:
            if row["episode_id"] == "calibration-episode":
                row["annotator_labels"] = {
                    "annotator-a": "positive", "annotator-b": "negative",
                }
                row["adjudicated_label"] = "uncertain"
                row["adjudicator_id"] = "senior-adjudicator"
        with self.assertRaisesRegex(ValueError, "both positive and negative"):
            calibrate_red_marker_detector(annotations, self.split, self.root)


if __name__ == "__main__":
    unittest.main()
