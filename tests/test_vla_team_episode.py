import json
import tempfile
import unittest
from pathlib import Path

from vla_team.episode import (
    EpisodeEvent, EpisodeEventKind, EpisodeTrace, ExperimentManifest,
)


class EpisodeEventTests(unittest.TestCase):
    def event(self, **overrides):
        values = {
            "event_id": "event-1",
            "episode_id": "episode-1",
            "robot_id": "robot-1",
            "step_index": 0,
            "timestamp": 1.0,
            "kind": EpisodeEventKind.OBSERVATION,
            "payload": {"frame_id": "frame-1"},
        }
        values.update(overrides)
        return EpisodeEvent(**values)

    def test_trace_separates_online_evidence_from_ground_truth(self):
        online = self.event()
        truth = self.event(
            event_id="truth-1",
            kind=EpisodeEventKind.GROUND_TRUTH,
            ground_truth_only=True,
            payload={"failure": True, "cause": "shared-occlusion"},
        )
        trace = EpisodeTrace("episode-1", (online, truth))
        self.assertEqual(trace.online_events(), (online,))
        self.assertEqual(trace.ground_truth_events(), (truth,))

    def test_rejects_ground_truth_leakage_flag_mismatch(self):
        with self.assertRaises(ValueError):
            self.event(kind=EpisodeEventKind.GROUND_TRUTH)
        with self.assertRaises(ValueError):
            self.event(ground_truth_only=True)

    def test_rejects_duplicate_event_ids_and_wrong_episode(self):
        event = self.event()
        with self.assertRaises(ValueError):
            EpisodeTrace("episode-1", (event, event))
        with self.assertRaises(ValueError):
            EpisodeTrace("episode-2", (event,))

    def test_rejects_out_of_order_timestamps(self):
        first = self.event()
        second = self.event(event_id="event-2", timestamp=0.5)
        with self.assertRaises(ValueError):
            EpisodeTrace("episode-1", (first, second))

    def test_rejects_non_finite_timestamp_and_payload(self):
        with self.assertRaises(ValueError):
            self.event(timestamp=float("nan"))
        with self.assertRaises(ValueError):
            self.event(payload={"score": float("inf")})

    def test_episode_serialization_is_strict_json(self):
        trace = EpisodeTrace("episode-1", (self.event(),))
        payload = json.loads(json.dumps(trace.to_dict(), allow_nan=False))
        self.assertEqual(payload["schema_version"], "vla-team-episode-0.1")
        self.assertEqual(payload["events"][0]["kind"], "observation")


class ExperimentManifestTests(unittest.TestCase):
    def manifest(self, **overrides):
        values = {
            "run_id": "run-001",
            "git_commit": "a" * 40,
            "config": {"episodes": 100, "rho": 0.3},
            "seed": 42,
            "protocol": "synthetic-correlated-failures-v1",
            "model_id": "model/checkpoint",
            "dataset_id": "dataset/name",
            "split": "test",
            "environment": {"python": "3.11"},
        }
        values.update(overrides)
        return ExperimentManifest(**values)

    def test_manifest_round_trips_as_json(self):
        manifest = self.manifest()
        decoded = json.loads(manifest.to_json())
        self.assertEqual(decoded["run_id"], "run-001")
        self.assertEqual(decoded["seed"], 42)
        self.assertEqual(decoded["schema_version"], "vla-team-manifest-0.1")

    def test_manifest_writes_parent_directories(self):
        manifest = self.manifest()
        with tempfile.TemporaryDirectory() as directory:
            target = manifest.write_json(Path(directory) / "nested" / "manifest.json")
            self.assertTrue(target.is_file())
            self.assertEqual(json.loads(target.read_text())["git_commit"], "a" * 40)

    def test_rejects_invalid_seed_and_non_json_config(self):
        with self.assertRaises(ValueError):
            self.manifest(seed=True)
        with self.assertRaises(ValueError):
            self.manifest(config={"bad": object()})
        with self.assertRaises(ValueError):
            self.manifest(environment={"bad": float("nan")})


if __name__ == "__main__":
    unittest.main()
