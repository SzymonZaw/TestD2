import unittest

from scripts.create_empirical_annotation_templates import build_templates
from vla_team.empirical_episode import EmpiricalTeamEpisode
from vla_team.error_correlation import analyze_pairwise


def trace(robot, step, model, checkpoint):
    return {
        "dataset": {"instruction": "pick the red block"},
        "model": {"model_id": model, "checkpoint": checkpoint},
        "pairing": {
            "pair_episode_id": "pair-1", "paired_trace_id": f"pair-1:step-{step}:{robot}",
            "cluster_id": "session-1", "condition": "nominal", "robot_id": robot,
            "pairing_type": "offline_paired_recordings",
        },
    }


class PairedSmolVLACaptureTests(unittest.TestCase):
    def test_template_groups_steps_and_preserves_robot_model_provenance(self):
        templates = build_templates([
            trace("A", 0, "smolvla:A", "checkpoint-A"),
            trace("B", 0, "smolvla:B", "checkpoint-B"),
            trace("A", 1, "smolvla:A", "checkpoint-A"),
            trace("B", 1, "smolvla:B", "checkpoint-B"),
        ])
        self.assertEqual(len(templates), 1)
        item = templates[0]
        self.assertEqual(item["robot_model_ids"], {"A": "smolvla:A", "B": "smolvla:B"})
        self.assertEqual(len(item["trace_refs"]["A"]), 2)
        parsed = EmpiricalTeamEpisode.from_dict(item)
        self.assertEqual(parsed.robot_checkpoints["B"], "checkpoint-B")
        self.assertIsNone(parsed.robots["A"].errors["perception"].value)
        self.assertEqual(parsed.robots["A"].errors["perception"].verification_status, "unverified")

    def test_template_rejects_mismatched_tasks(self):
        a = trace("A", 0, "m", "c")
        b = trace("B", 0, "m", "c")
        b["dataset"]["instruction"] = "different task"
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            build_templates([a, b])

    def test_analyzer_separates_robot_specific_model_pairs(self):
        from vla_team.empirical_episode import SCHEMA_VERSION
        def annotated(index, model_a, model_b):
            def ann(value):
                return {"value": value, "ground_truth_source": "independent_annotation",
                        "labeler": "reviewer", "verification_status": "verified"}
            return EmpiricalTeamEpisode.from_dict({
                "schema_version": SCHEMA_VERSION, "episode_id": f"ep-{index}",
                "cluster_id": f"cluster-{index}", "condition": "nominal",
                "task_id": "pick", "execution_mode": "offline_inference",
                "model_id": "paired", "checkpoint_revision": None,
                "robot_model_ids": {"A": model_a, "B": model_b},
                "robot_checkpoints": {"A": "ckpt-A", "B": "ckpt-B"},
                "trace_refs": {"A": [f"a-{index}"], "B": [f"b-{index}"]},
                "robots": {rid: {"errors": {
                    kind: ann(bool(index % 2) if rid == "A" else bool(index % 2))
                    for kind in ("perception", "action", "execution")
                }} for rid in ("A", "B")},
            })
        report = analyze_pairwise([
            annotated(0, "model-a1", "model-b"), annotated(1, "model-a1", "model-b"),
            annotated(2, "model-a2", "model-b"), annotated(3, "model-a2", "model-b"),
        ], bootstrap_samples=0)
        pairs = {tuple(row["model_pair"]) for row in report["results"]}
        self.assertEqual(pairs, {("model-a1", "model-b"), ("model-a2", "model-b")})


if __name__ == "__main__":
    unittest.main()
