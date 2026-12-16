import hashlib
import tempfile
import unittest
from pathlib import Path

from vla_team.synchronized_perception import (
    SCHEMA_VERSION,
    diagnose_synchronized_records,
    parse_synchronized_step,
    verify_frame_references,
)


class SynchronizedPhysicalPerceptionTests(unittest.TestCase):
    robot_ids = ("robot-1", "robot-2")

    def record(self, step, *, camera=("0.1", "0.9"), sensor=(True, True),
               origin="physical", timestamp=None):
        timestamp = float(step) if timestamp is None else timestamp
        robots = {}
        for index, robot in enumerate(self.robot_ids):
            robots[robot] = {
                "camera": {
                    "origin": origin,
                    "camera_id": f"cam-{robot}",
                    "frame_ref": f"frames/{robot}/{step}.png",
                    "frame_sha256": ("%064x" % (step * 10 + index + 1)),
                    "timestamp_s": timestamp + index * 0.001,
                    "detector_id": "detector-v1",
                    "hazard_confidence": float(camera[index]),
                    "confidence_threshold": 0.5,
                },
                "independent_sensor": {
                    "origin": origin,
                    "sensor_type": "lidar",
                    "sensor_id": f"lidar-{robot}",
                    "sample_ref": f"lidar/{robot}/{step}",
                    "timestamp_s": timestamp + index * 0.001,
                    "hazard_detected": sensor[index],
                },
            }
        return {
            "schema_version": SCHEMA_VERSION,
            "episode_id": "physical-episode-1",
            "step_index": step,
            "timestamp_s": timestamp,
            "robots": robots,
        }

    def test_persistent_single_camera_miss_is_localized_from_physical_measurements(self):
        records = [self.record(i) for i in range(3)]
        result = diagnose_synchronized_records(
            records, self.robot_ids, minimum_persistent_steps=3
        )
        final = result["diagnoses"][-1]
        self.assertEqual(final["diagnosis_status"], "identified")
        self.assertEqual(final["candidate_faulty_robots"], ["robot-1"])
        self.assertEqual(
            final["evidence_source"],
            "physical_rgb_detector_vs_independent_physical_sensor",
        )
        self.assertLessEqual(result["max_timestamp_skew_s"], 0.05)

    def test_shared_camera_miss_remains_ambiguous(self):
        records = [self.record(i, camera=("0.1", "0.2")) for i in range(3)]
        result = diagnose_synchronized_records(
            records, self.robot_ids, minimum_persistent_steps=3
        )
        final = result["diagnoses"][-1]
        self.assertEqual(final["diagnosis_status"], "ambiguous")
        self.assertEqual(final["candidate_faulty_robots"], list(self.robot_ids))

    def test_no_independent_hazard_cues_is_unknown(self):
        records = [self.record(i, sensor=(False, False)) for i in range(3)]
        result = diagnose_synchronized_records(
            records, self.robot_ids, minimum_persistent_steps=3
        )
        self.assertEqual(result["diagnoses"][-1]["diagnosis_status"], "unknown")

    def test_timestamp_skew_is_rejected(self):
        record = self.record(0)
        record["robots"]["robot-2"]["camera"]["timestamp_s"] = 0.2
        with self.assertRaisesRegex(ValueError, "timestamp skew"):
            parse_synchronized_step(record, self.robot_ids, max_timestamp_skew_s=0.05)

    def test_non_physical_origin_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "physical-origin"):
            parse_synchronized_step(
                self.record(0, origin="simulation"), self.robot_ids
            )

    def test_ground_truth_fields_are_rejected(self):
        record = self.record(0)
        record["ground_truth"] = {"robot-1": "faulty"}
        with self.assertRaisesRegex(ValueError, "forbidden ground-truth"):
            parse_synchronized_step(record, self.robot_ids)

    def test_missing_robot_channel_is_rejected(self):
        record = self.record(0)
        del record["robots"]["robot-2"]
        with self.assertRaisesRegex(ValueError, "exactly the configured"):
            parse_synchronized_step(record, self.robot_ids)

    def test_frame_references_are_verified_against_sha256(self):
        record = self.record(0)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for robot in self.robot_ids:
                relative = Path(record["robots"][robot]["camera"]["frame_ref"])
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                payload = ("rgb-frame-" + robot).encode()
                target.write_bytes(payload)
                record["robots"][robot]["camera"]["frame_sha256"] = hashlib.sha256(payload).hexdigest()
            result = verify_frame_references([record], root)
            self.assertEqual(result["frames_verified"], 2)

    def test_frame_hash_mismatch_is_rejected(self):
        record = self.record(0)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for robot in self.robot_ids:
                relative = Path(record["robots"][robot]["camera"]["frame_ref"])
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"not-the-recorded-frame")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                verify_frame_references([record], root)

    def test_frame_path_traversal_is_rejected(self):
        record = self.record(0)
        record["robots"]["robot-1"]["camera"]["frame_ref"] = "../outside.png"
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "escapes frame_root"):
                verify_frame_references([record], directory)

    def test_nonconsecutive_steps_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "strictly consecutive"):
            diagnose_synchronized_records(
                [self.record(0), self.record(2)], self.robot_ids
            )

    def test_duplicate_timestamp_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "increase strictly"):
            diagnose_synchronized_records(
                [self.record(0), self.record(1, timestamp=0.0)], self.robot_ids
            )


if __name__ == "__main__":
    unittest.main()
