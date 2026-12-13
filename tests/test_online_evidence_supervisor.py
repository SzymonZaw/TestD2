import unittest

from vla_team.closed_loop_supervisor import OnlineEvidenceSupervisor, SupervisorState
from vla_team.evidence_diagnosis import EvidenceStep


class OnlineEvidenceSupervisorTests(unittest.TestCase):
    def test_alarm_stops_all_robots(self):
        supervisor = OnlineEvidenceSupervisor(clear_steps_to_resume=2)
        evidence = EvidenceStep(0, ("r1", "r2"), (False, False), True)
        state, commands, reason = supervisor.process_step(evidence)
        self.assertIs(state, SupervisorState.STOPPED)
        self.assertEqual(commands, {"r1": "hold", "r2": "hold"})
        self.assertEqual(reason, "hazard_evidence_stop")

    def test_resume_requires_consecutive_clear_steps(self):
        supervisor = OnlineEvidenceSupervisor(clear_steps_to_resume=2)
        supervisor.process_step(EvidenceStep(0, ("r1", "r2"), (False, False), True))
        state, commands, _ = supervisor.process_step(
            EvidenceStep(1, ("r1", "r2"), (False, False), False))
        self.assertIs(state, SupervisorState.STOPPED)
        self.assertEqual(set(commands.values()), {"hold"})
        state, commands, reason = supervisor.process_step(
            EvidenceStep(2, ("r1", "r2"), (False, False), False))
        self.assertIs(state, SupervisorState.ACTIVE)
        self.assertEqual(set(commands.values()), {"advance"})
        self.assertEqual(reason, "resume_after_consecutive_clear_evidence")

    def test_unavailable_independent_channel_fails_closed(self):
        supervisor = OnlineEvidenceSupervisor()
        state, commands, _ = supervisor.process_step(
            EvidenceStep(0, ("r1", "r2"), (False, False), None))
        self.assertIs(state, SupervisorState.STOPPED)
        self.assertEqual(set(commands.values()), {"hold"})


if __name__ == "__main__":
    unittest.main()
