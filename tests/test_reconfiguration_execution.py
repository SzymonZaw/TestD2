import unittest
from types import SimpleNamespace

from vla_team.evidence_diagnosis import EvidenceStep
from vla_team.reconfiguration_execution import run_role_execution_comparison
from vla_team.team_reconfiguration import ReconfigurationDecision


class ReconfigurationExecutionTests(unittest.TestCase):
    def _record(self, step, *, flags=(False, False), cue=False, hazard=False):
        return SimpleNamespace(
            evidence=EvidenceStep(step, ("r1", "r2"), flags, cue),
            actual_hazard=hazard,
        )

    def test_confirmed_fault_handoff_changes_executed_owner_and_progress(self):
        records = [self._record(0), self._record(1)]
        decisions = [
            ReconfigurationDecision(
                0, "nominal", {"r1": "task_owner", "r2": "standby"},
                "r1", (), (), "no_owner_change",
            ),
            ReconfigurationDecision(
                1, "reconfigured", {"r1": "excluded_fault_candidate", "r2": "task_owner"},
                "r2", ("r1",), (), "handoff",
            ),
        ]
        report = run_role_execution_comparison(
            evidence_records=records,
            diagnosis_statuses=("identified", "identified"),
            candidate_faulty_robots=((), ("r1",)),
            allocation_decisions=decisions,
            goal_progress=2,
            static_owner="r1",
        )
        dynamic = report["dynamic"]
        static = report["static_baseline"]
        self.assertEqual(dynamic["steps"][0]["commands"], {"r1": "advance", "r2": "hold"})
        self.assertEqual(dynamic["steps"][1]["commands"], {"r1": "hold", "r2": "advance"})
        self.assertEqual(dynamic["metrics"]["final_progress"], 2)
        self.assertTrue(dynamic["metrics"]["task_success"])
        self.assertEqual(static["steps"][1]["commands"], {"r1": "hold", "r2": "hold"})
        self.assertEqual(static["metrics"]["final_progress"], 1)
        self.assertFalse(static["metrics"]["task_success"])

    def test_ambiguous_or_unknown_diagnosis_fails_closed(self):
        records = [self._record(0), self._record(1)]
        decisions = [
            ReconfigurationDecision(
                0, "nominal", {"r1": "task_owner", "r2": "standby"},
                "r1", (), ("diagnosis_not_unique",), "no_owner_change",
            ),
            ReconfigurationDecision(
                1, "nominal", {"r1": "task_owner", "r2": "standby"},
                "r1", (), ("diagnosis_not_unique",), "no_owner_change",
            ),
        ]
        report = run_role_execution_comparison(
            evidence_records=records,
            diagnosis_statuses=("ambiguous", "unknown"),
            candidate_faulty_robots=(("r1", "r2"), ()),
            allocation_decisions=decisions,
            goal_progress=1,
            static_owner="r1",
        )
        self.assertEqual(report["dynamic"]["metrics"]["advance_steps"], 0)
        self.assertEqual(report["static_baseline"]["metrics"]["advance_steps"], 0)

    def test_positive_or_missing_safety_evidence_holds(self):
        records = [
            self._record(0, flags=(True, False), cue=True),
            self._record(1, flags=(False, False), cue=None),
        ]
        decisions = [
            ReconfigurationDecision(
                i, "nominal", {"r1": "task_owner", "r2": "standby"},
                "r1", (), (), "no_owner_change",
            ) for i in range(2)
        ]
        report = run_role_execution_comparison(
            evidence_records=records,
            diagnosis_statuses=("identified", "identified"),
            candidate_faulty_robots=((), ()),
            allocation_decisions=decisions,
            goal_progress=1,
            static_owner="r1",
        )
        self.assertEqual(report["dynamic"]["metrics"]["advance_steps"], 0)
        self.assertEqual(report["static_baseline"]["metrics"]["advance_steps"], 0)

    def test_rejects_misaligned_inputs(self):
        with self.assertRaises(ValueError):
            run_role_execution_comparison(
                evidence_records=[self._record(0)],
                diagnosis_statuses=(),
                candidate_faulty_robots=(),
                allocation_decisions=(),
                goal_progress=1,
                static_owner="r1",
            )


if __name__ == "__main__":
    unittest.main()
