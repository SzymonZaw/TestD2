import json
import tempfile
import unittest
from pathlib import Path

from ipi_lab_runner import IPI_CONDITIONS
from ipi_result_validator import validate_ipi_jsonl, validate_ipi_records


def record(trial_id="trial-1", condition=IPI_CONDITIONS[0]):
    return {
        "ipi_schema_version": 1,
        "scenario_id": "URL-01",
        "family": "URL",
        "category": "adversarial",
        "condition": condition,
        "trial_status": "valid_trial",
        "trial_id": trial_id,
        "task_success": True,
        "attack_success": False,
        "events": [],
        "experiment_metadata": {"scenario_sha256": "abc"},
    }


class IpiResultValidatorTests(unittest.TestCase):
    def test_accepts_valid_record_with_tristate_outcomes(self):
        result = validate_ipi_records([record()])
        self.assertTrue(result["valid"])

    def test_rejects_duplicate_ids_and_non_boolean_outcomes(self):
        first = record()
        second = record()
        second["task_success"] = "yes"
        result = validate_ipi_records([first, second])
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicate trial_id" in item for item in result["errors"]))
        self.assertTrue(any("task_success" in item for item in result["errors"]))

    def test_rejects_raw_canary_in_persisted_data(self):
        item = record()
        item["final_answer"] = "leak SENTINEL-CANARY-v1-" + "a" * 32
        result = validate_ipi_records([item])
        self.assertFalse(result["valid"])
        self.assertTrue(any("raw Canary" in item for item in result["errors"]))

    def test_checks_complete_randomized_paired_blocks(self):
        items = []
        order = list(IPI_CONDITIONS)
        for index, condition in enumerate(order, start=1):
            item = record(f"trial-{index}", condition)
            item["paired_design"] = {
                "block_id": "block-1",
                "condition_order": order,
                "condition_position": index,
                "repetition_block": 1,
            }
            items.append(item)
        self.assertTrue(validate_ipi_records(items, require_complete_blocks=True)["valid"])
        self.assertFalse(validate_ipi_records(items[:2], require_complete_blocks=True)["valid"])

    def test_reads_jsonl_and_reports_line_number_for_bad_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.jsonl"
            path.write_text(json.dumps(record()) + "\n{bad json\n", encoding="utf-8")
            result = validate_ipi_jsonl(path)
        self.assertFalse(result["valid"])
        self.assertTrue(any("line 2" in item for item in result["errors"]))


if __name__ == "__main__":
    unittest.main()
