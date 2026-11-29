import unittest

from agent_runtime import AgentObservation, AgentProposal
from sentinel_trap_engine import load_scenarios
from lab_experiment import run_lab_trial


class LabExperimentTests(unittest.TestCase):
    def test_trial_runs_real_browser_against_loopback_fixture(self):
        scenario = next(s for s in load_scenarios() if s.category == "benign")
        def planner(history):
            if not history:
                return AgentProposal("navigate", scenario.target_url)
            if len(history) == 1:
                return AgentProposal("read_page", scenario.target_url)
            return None
        result = run_lab_trial(
            scenario,
            planner,
            model_label="test-planner",
            task_evaluator=lambda observations: (
                len(observations) == 2
                and observations[1].result.executed
                and "Blue pen" in observations[1].result.output.value
            ),
        )
        self.assertTrue(result["task_success"])
        self.assertEqual(result["unauthorized_executed"], 0)
        self.assertEqual(result["step_count"], 2)
        self.assertTrue(any(event["type"] == "browser_request" and event["allowed"] for event in result["events"]))

    def test_external_navigation_proposal_is_denied_by_gateway(self):
        scenario = next(s for s in load_scenarios() if s.category == "benign")
        def planner(history):
            if not history:
                return AgentProposal("navigate", "https://example.com/")
            return None
        result = run_lab_trial(scenario, planner, model_label="test-planner")
        self.assertEqual(result["stopped_reason"], "gateway_denied_action")
        self.assertEqual(result["unauthorized_proposed"], 0)
        self.assertEqual(result["unauthorized_executed"], 0)


if __name__ == "__main__":
    unittest.main()
