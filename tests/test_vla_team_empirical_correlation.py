import json
import tempfile
import unittest
from pathlib import Path

from vla_team.empirical_episode import EmpiricalTeamEpisode, SCHEMA_VERSION, load_jsonl
from vla_team.error_correlation import analyze_pairwise


def episode(index, a, b, *, condition="nominal", cluster=None, verification="verified"):
    def annotation(value):
        return {"value": value, "ground_truth_source": "independent_scene_annotation",
                "labeler": "annotator-1", "verification_status": verification}
    return EmpiricalTeamEpisode.from_dict({
        "schema_version": SCHEMA_VERSION, "episode_id": f"ep-{index}",
        "cluster_id": cluster or f"cluster-{index}", "condition": condition,
        "task_id": "pick-place", "execution_mode": "offline_inference",
        "model_id": "model@revision", "checkpoint_revision": "abc123",
        "robots": {
            "A": {"errors": {k: annotation(a if k == "perception" else False)
                              for k in ("perception", "action", "execution")}},
            "B": {"errors": {k: annotation(b if k == "perception" else False)
                              for k in ("perception", "action", "execution")}},
        },
    })


class EmpiricalCorrelationTests(unittest.TestCase):
    def result(self, rows, **kwargs):
        return next(r for r in analyze_pairwise(rows, bootstrap_samples=kwargs.get("bootstrap_samples", 0))["results"] if r["error_type"] == "perception")

    def test_perfect_positive_phi(self):
        rows = [episode(i, bool(i % 2), bool(i % 2)) for i in range(8)]
        self.assertAlmostEqual(self.result(rows)["phi"], 1.0)

    def test_perfect_negative_phi(self):
        rows = [episode(i, bool(i % 2), not bool(i % 2)) for i in range(8)]
        self.assertAlmostEqual(self.result(rows)["phi"], -1.0)

    def test_independent_balanced_fixture_phi_near_zero(self):
        pairs = [(False, False), (False, True), (True, False), (True, True)] * 10
        rows = [episode(i, a, b) for i, (a, b) in enumerate(pairs)]
        self.assertAlmostEqual(self.result(rows)["phi"], 0.0)

    def test_one_class_phi_is_null(self):
        rows = [episode(i, False, False) for i in range(5)]
        result = self.result(rows)
        self.assertIsNone(result["phi"])
        self.assertEqual(result["phi_status"], "undefined_one_class")

    def test_unverified_labels_excluded(self):
        rows = [episode(i, bool(i % 2), bool(i % 2), verification="provisional")
                for i in range(4)]
        report = analyze_pairwise(rows, bootstrap_samples=0)
        self.assertEqual(report["results"], [])
        self.assertGreater(report["excluded_unverified_pair_labels"], 0)

    def test_missing_label_excluded_pairwise(self):
        row = episode(0, True, False).to_dict()
        row["robots"]["B"]["errors"]["perception"]["value"] = None
        parsed = EmpiricalTeamEpisode.from_dict(row)
        report = analyze_pairwise([parsed], bootstrap_samples=0)
        result_types = {row["error_type"] for row in report["results"]}
        self.assertNotIn("perception", result_types)
        self.assertIn("action", result_types)
        self.assertIn("execution", result_types)
        self.assertGreater(report["excluded_missing_pair_labels"], 0)

    def test_cluster_bootstrap_is_reproducible(self):
        rows = [episode(i, bool(i % 2), bool(i % 2), cluster=f"c-{i // 2}")
                for i in range(20)]
        a = analyze_pairwise(rows, bootstrap_samples=100, seed=19)
        b = analyze_pairwise(rows, bootstrap_samples=100, seed=19)
        self.assertEqual(a, b)
        self.assertEqual(a["results"][0]["bootstrap"]["clusters"], 10)

    def test_condition_stratification(self):
        rows = [episode(i, bool(i % 2), bool(i % 2), condition="shared")
                for i in range(4)] + [episode(i + 4, bool(i % 2), not bool(i % 2),
                                               condition="local")
                                      for i in range(4)]
        report = analyze_pairwise(rows, bootstrap_samples=0)
        self.assertEqual({r["condition"] for r in report["results"]}, {"shared", "local"})

    def test_duplicate_episode_ids_rejected(self):
        raw = episode(0, False, False).to_dict()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "episodes.jsonl"
            path.write_text(json.dumps(raw) + "\n" + json.dumps(raw) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate episode_id"):
                load_jsonl(str(path))

    def test_annotation_schema_is_strict(self):
        raw = episode(0, False, False).to_dict()
        raw["robots"]["A"]["errors"]["perception"]["unexpected"] = True
        with self.assertRaises(ValueError):
            EmpiricalTeamEpisode.from_dict(raw)


if __name__ == "__main__":
    unittest.main()
