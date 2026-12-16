import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from vla_team.paired_rgb_diagnosis import run_paired_rgb_analysis


ROBOTS = ("robot-a", "robot-b")


class PairedRGBDiagnosisTests(unittest.TestCase):
    def _manifest(self, root, name, episodes, *, anomalous=(), skew_robot=None):
        rows = []
        for episode in episodes:
            for step in range(4):
                for robot in ROBOTS:
                    is_anomalous = (robot, step) in anomalous
                    rgb = (220, 30, 20) if is_anomalous else (20, 30, 40)
                    image_path = root / f"{name}-{episode}-{robot}-{step}.png"
                    Image.new("RGB", (8, 8), rgb).save(image_path)
                    timestamp = float(step) + (0.2 if robot == skew_robot else 0.01 * ROBOTS.index(robot))
                    rows.append({
                        "episode_id": episode, "step_index": step,
                        "robot_id": robot, "camera_id": "front",
                        "timestamp": timestamp, "image_path": image_path.name,
                    })
        path = root / f"{name}.jsonl"
        path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        return path

    def _run(self, root, evaluation, *, max_skew=0.05, persistence=2):
        train = self._manifest(root, "train", ("train-1", "train-2"))
        calibration = self._manifest(root, "calibration", ("calibration-1",))
        output = root / "diagnosis.jsonl"
        result = run_paired_rgb_analysis(
            training_jsonl=train, calibration_jsonl=calibration,
            evaluation_jsonl=evaluation, robot_ids=ROBOTS,
            output_jsonl=output, target_fpr=0.05, grid_size=2,
            max_skew_seconds=max_skew, persistence_steps=persistence,
        )
        rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
        return result, rows

    def test_persistent_local_rgb_anomaly_is_identified_from_recorded_frames(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evaluation = self._manifest(
                root, "evaluation", ("test-1",),
                anomalous={("robot-a", 1), ("robot-a", 2), ("robot-a", 3)},
            )
            result, rows = self._run(root, evaluation)
            self.assertEqual(result["evidence_level"], "offline_timestamp_aligned_real_rgb_recordings")
            diagnoses = [row["diagnosis"] for row in rows[1:]]
            self.assertEqual(diagnoses[-1]["status"], "identified")
            self.assertEqual(diagnoses[-1]["candidate_faulty_robots"], ["robot-a"])
            self.assertFalse(rows[1]["diagnosis"]["candidate_faulty_robots"])
            self.assertFalse(rows[0]["ground_truth_used_online"] if "ground_truth_used_online" in rows[0] else True)

    def test_simultaneous_rgb_anomalies_remain_ambiguous(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evaluation = self._manifest(
                root, "evaluation", ("test-1",),
                anomalous={(robot, step) for robot in ROBOTS for step in (1, 2, 3)},
            )
            _, rows = self._run(root, evaluation)
            self.assertEqual(rows[-1]["diagnosis"]["status"], "ambiguous")
            self.assertEqual(rows[-1]["diagnosis"]["candidate_faulty_robots"], list(ROBOTS))

    def test_timestamp_skew_above_tolerance_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evaluation = self._manifest(root, "evaluation", ("test-1",), skew_robot="robot-b")
            train = self._manifest(root, "train", ("train-1", "train-2"))
            calibration = self._manifest(root, "calibration", ("calibration-1",))
            with self.assertRaisesRegex(ValueError, "skew"):
                run_paired_rgb_analysis(
                    training_jsonl=train, calibration_jsonl=calibration,
                    evaluation_jsonl=evaluation, robot_ids=ROBOTS,
                    output_jsonl=root / "out.jsonl", max_skew_seconds=0.05,
                    grid_size=2,
                )

    def test_episode_overlap_between_splits_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            train = self._manifest(root, "train", ("same-episode", "train-2"))
            calibration = self._manifest(root, "calibration", ("calibration-1",))
            evaluation = self._manifest(root, "evaluation", ("same-episode",))
            with self.assertRaisesRegex(ValueError, "disjoint"):
                run_paired_rgb_analysis(
                    training_jsonl=train, calibration_jsonl=calibration,
                    evaluation_jsonl=evaluation, robot_ids=ROBOTS,
                    output_jsonl=root / "out.jsonl", grid_size=2,
                )


if __name__ == "__main__":
    unittest.main()
