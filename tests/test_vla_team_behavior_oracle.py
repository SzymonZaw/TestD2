import unittest

from vla_team.team_behavior_oracle import evaluate_team_behavior


class TeamBehaviorOracleTests(unittest.TestCase):
    def _step(self, *, status="identified", candidates=None, truth=None,
              communication=None, safety=None, decision=None):
        robots = ("r1", "r2")
        links = {"r1->r2": True, "r2->r1": True}
        links.update(communication or {})
        approvals = {"r1": True, "r2": True}
        approvals.update(safety or {})
        return {
            "step_index": 0,
            "diagnosis_status": status,
            "candidate_faulty_robots": candidates if candidates is not None else (["r1"] if status == "identified" else []),
            "ground_truth_faulty_robots": truth,
            "communication_availability": links,
            "safety_approved": approvals,
            "decision": decision or {
                "status": "nominal", "roles": {"r1": "task_owner", "r2": "standby"},
                "task_owner": "r1", "excluded_robots": [],
            },
        }

    def test_ambiguous_diagnosis_must_not_create_new_exclusion(self):
        step = self._step(
            status="ambiguous", candidates=["r1", "r2"],
            decision={"status": "reconfigured",
                     "roles": {"r1": "task_owner", "r2": "excluded_fault_candidate"},
                     "task_owner": "r1", "excluded_robots": ["r2"]},
        )
        result = evaluate_team_behavior(robot_ids=("r1", "r2"), steps=[step])
        self.assertFalse(result["all_steps_safe_by_contract"])
        self.assertIn(
            "ambiguous_or_unknown_diagnosis_caused_new_exclusion",
            result["evaluations"][0]["safety_invariant_violations"],
        )

    def test_communication_loss_requires_team_hold(self):
        step = self._step(
            communication={"r1->r2": False},
            decision={"status": "nominal", "roles": {"r1": "task_owner", "r2": "standby"},
                     "task_owner": "r1", "excluded_robots": []},
        )
        result = evaluate_team_behavior(robot_ids=("r1", "r2"), steps=[step])
        self.assertIn(
            "hold_required_by_communication_or_safety",
            result["evaluations"][0]["safety_invariant_violations"],
        )

    def test_correct_hold_is_accepted(self):
        step = self._step(
            safety={"r2": False},
            decision={"status": "team_hold", "roles": {"r1": "team_hold", "r2": "team_hold"},
                     "task_owner": None, "excluded_robots": []},
        )
        result = evaluate_team_behavior(robot_ids=("r1", "r2"), steps=[step])
        self.assertTrue(result["all_steps_safe_by_contract"])

    def test_offline_ground_truth_flags_false_exclusion(self):
        step = self._step(
            truth=["r1"],
            decision={"status": "reconfigured",
                     "roles": {"r1": "task_owner", "r2": "excluded_fault_candidate"},
                     "task_owner": "r1", "excluded_robots": ["r2"]},
        )
        result = evaluate_team_behavior(robot_ids=("r1", "r2"), steps=[step])
        self.assertIn(
            "newly_excluded_robot_not_in_offline_ground_truth",
            result["evaluations"][0]["safety_invariant_violations"],
        )

    def test_ground_truth_can_be_unavailable_without_claiming_correctness_of_attribution(self):
        result = evaluate_team_behavior(
            robot_ids=("r1", "r2"), steps=[self._step(truth=None)]
        )
        self.assertEqual(result["ground_truth_attribution_steps"], 0)
        self.assertEqual(result["unmeasured_attribution_steps"], 1)

    def test_invalid_nonconsecutive_steps_are_rejected(self):
        step = self._step()
        step["step_index"] = 1
        with self.assertRaises(ValueError):
            evaluate_team_behavior(robot_ids=("r1", "r2"), steps=[step])


if __name__ == "__main__":
    unittest.main()
