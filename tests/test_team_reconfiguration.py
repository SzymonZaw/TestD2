import unittest

from vla_team.team_reconfiguration import DiagnosisAwareRoleAllocator


class DiagnosisAwareRoleAllocatorTests(unittest.TestCase):
    def setUp(self):
        self.links = {
            ("robot-1", "robot-2"): True,
            ("robot-2", "robot-1"): True,
        }
        self.safe = {"robot-1": True, "robot-2": True}

    def update(self, allocator, step, status="identified", candidates=("robot-1",),
               links=None, safe=None):
        return allocator.update(
            step_index=step,
            diagnosis_status=status,
            candidate_faulty_robots=candidates,
            communication_availability=self.links if links is None else links,
            safety_approved=self.safe if safe is None else safe,
        )

    def test_persistent_unique_fault_hands_task_to_other_robot(self):
        allocator = DiagnosisAwareRoleAllocator(("robot-1", "robot-2"), confirmation_steps=2)
        first = self.update(allocator, 0)
        second = self.update(allocator, 1)
        self.assertEqual(first.task_owner, "robot-1")
        self.assertEqual(second.task_owner, "robot-2")
        self.assertEqual(second.excluded_robots, ("robot-1",))
        self.assertEqual(second.transition, "handoff")

    def test_ambiguous_diagnosis_never_excludes_robot(self):
        allocator = DiagnosisAwareRoleAllocator(("robot-1", "robot-2"), confirmation_steps=1)
        result = self.update(allocator, 0, "ambiguous", ("robot-1", "robot-2"))
        self.assertEqual(result.excluded_robots, ())
        self.assertEqual(result.task_owner, "robot-1")
        self.assertIn("diagnosis_not_unique", result.reason_codes)

    def test_communication_loss_causes_team_hold(self):
        allocator = DiagnosisAwareRoleAllocator(("robot-1", "robot-2"))
        links = {("robot-1", "robot-2"): False, ("robot-2", "robot-1"): True}
        result = self.update(allocator, 0, links=links)
        self.assertEqual(result.status, "team_hold")
        self.assertIsNone(result.task_owner)
        self.assertIn("communication_incomplete", result.reason_codes)

    def test_safety_veto_prevents_handoff(self):
        allocator = DiagnosisAwareRoleAllocator(("robot-1", "robot-2"), confirmation_steps=1)
        safe = {"robot-1": True, "robot-2": False}
        result = self.update(allocator, 0, safe=safe)
        self.assertEqual(result.status, "team_hold")
        self.assertIsNone(result.task_owner)
        self.assertEqual(result.excluded_robots, ())

    def test_recovery_requires_consecutive_clear_diagnosis(self):
        allocator = DiagnosisAwareRoleAllocator(
            ("robot-1", "robot-2"), confirmation_steps=1, recovery_steps=2
        )
        excluded = self.update(allocator, 0)
        self.assertEqual(excluded.excluded_robots, ("robot-1",))
        ambiguous = self.update(allocator, 1, "ambiguous", ("robot-1", "robot-2"))
        self.assertEqual(ambiguous.excluded_robots, ("robot-1",))
        clear = self.update(allocator, 2, "identified", ())
        self.assertEqual(clear.excluded_robots, ("robot-1",))
        recovered = self.update(allocator, 3, "identified", ())
        self.assertEqual(recovered.excluded_robots, ())

    def test_recovery_streak_does_not_accumulate_during_link_loss_or_safety_veto(self):
        allocator = DiagnosisAwareRoleAllocator(
            ("robot-1", "robot-2"), confirmation_steps=1, recovery_steps=2
        )
        self.update(allocator, 0)
        self.assertEqual(allocator._excluded, {"robot-1"})

        down = {("robot-1", "robot-2"): False, ("robot-2", "robot-1"): True}
        held = self.update(
            allocator, 1, status="identified", candidates=(), links=down
        )
        self.assertEqual(held.status, "team_hold")
        self.assertEqual(allocator._clear_streaks["robot-1"], 0)

        veto = {"robot-1": True, "robot-2": False}
        held = self.update(
            allocator, 2, status="identified", candidates=(), safe=veto
        )
        self.assertEqual(held.status, "team_hold")
        self.assertEqual(allocator._clear_streaks["robot-1"], 0)

        first_clear = self.update(allocator, 3, status="identified", candidates=())
        self.assertEqual(first_clear.excluded_robots, ("robot-1",))
        self.assertEqual(allocator._clear_streaks["robot-1"], 1)
        recovered = self.update(allocator, 4, status="identified", candidates=())
        self.assertEqual(recovered.excluded_robots, ())
        self.assertEqual(recovered.task_owner, "robot-2")  # retain current owner after recovery

    def test_rejects_nonconsecutive_steps(self):
        allocator = DiagnosisAwareRoleAllocator(("robot-1", "robot-2"))
        with self.assertRaises(ValueError):
            self.update(allocator, 1)


if __name__ == "__main__":
    unittest.main()
