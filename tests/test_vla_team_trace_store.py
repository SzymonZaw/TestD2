import json
import tempfile
import unittest
from pathlib import Path

from vla_team.trace_store import append_trace_jsonl, build_smolvla_trace_record
from vla_team.vla_interface import VLAActionProposal, VLAObservation


class TraceStoreTests(unittest.TestCase):
    def _record(self):
        obs = VLAObservation("ds:episode-0", "robot-0", 0, "Pick the cube", {
            "observation.state": [0.1, 0.2],
        })
        proposal = VLAActionProposal(
            "ds:episode-0", "robot-0", 0, "lerobot-smolvla:test",
            {"action_chunk": (0.3, 0.4), "action_shape": "1x2"},
        )
        return build_smolvla_trace_record(
            observation=obs, proposal=proposal,
            frame={"observation.state": [0.1, 0.2], "action": [0.0, 0.0]},
            dataset_id="org/dataset", episode=0, step=0, frame_index=12,
            checkpoint="org/model", checkpoint_config_class="SmolVLAConfig",
            checkpoint_input_features={"observation.state": {"type": "STATE", "shape": [2]}},
            rename_map={}, empty_cameras=0, device="cpu", python_version="3.11",
            torch_version="2.x", lerobot_version="0.4.4", inference_seconds=1.25,
            action_audit={"comparability": "not_established"},
        )

    def test_record_separates_dataset_action_from_proposal_and_never_executes(self):
        record = self._record()
        self.assertEqual(record["dataset"]["reference_action_from_dataset"], [0.0, 0.0])
        self.assertEqual(record["proposal"]["action"]["action_chunk"], [0.3, 0.4])
        self.assertFalse(record["execution"]["executed"])
        self.assertEqual(record["dataset"]["frame_index"], 12)
        self.assertEqual(record["action_audit"]["comparability"], "not_established")

    def test_jsonl_append_writes_one_parseable_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = append_trace_jsonl(Path(tmp) / "nested" / "trace.jsonl", self._record())
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["schema_version"], "vla-team-trace-0.1")

    def test_rejects_non_finite_inference_time(self):
        with self.assertRaises(ValueError):
            record = self._record()
            record["runtime"]["inference_seconds"] = float("nan")
            append_trace_jsonl("unused.jsonl", record)


if __name__ == "__main__":
    unittest.main()
