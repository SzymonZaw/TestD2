import unittest

from vla_team.action_anomaly import ActionProposalSample, fit_robust_action_profile
from vla_team.detectors import DetectorRecord, fit_threshold_detector
from vla_team.team_runner import TeamMonitoringRunner
from vla_team.safety_gateway import SafetyGateway, SafetyLimits, SafetyState, SafetyStatus
from vla_team.vla_interface import DeterministicStubVLA, VLAActionProposal, VLAObservation


def profile(robot_id):
    samples = [
        ActionProposalSample(f"train-{i}", robot_id, {"joint": value})
        for i, value in enumerate((0.0, 0.1, -0.1, 0.05))
    ]
    return fit_robust_action_profile(samples)


def threshold(robot_id):
    records = [
        DetectorRecord(f"cal-{i}", robot_id, score, False, "calibration")
        for i, score in enumerate((0.0, 0.05, 0.1, 0.15))
    ]
    return fit_threshold_detector(records, target_false_positive_rate=0.25)


class NumericStub:
    def __init__(self, model_id, action):
        self._model_id = model_id
        self._action = action

    @property
    def model_id(self):
        return self._model_id

    def propose(self, observation):
        return VLAActionProposal(
            observation.episode_id, observation.robot_id, observation.step_index,
            self.model_id, {"packed": self._action},
        )


class TeamMonitoringRunnerTests(unittest.TestCase):
    def setUp(self):
        self.robot_ids = ("r1", "r2")
        self.runner = TeamMonitoringRunner(
            adapters={
                robot: NumericStub(f"model-{robot}", 0.0)
                for robot in self.robot_ids
            },
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
        )
        self.runner.reset_episode("episode-1")

    def observations(self, step=0):
        return {
            robot: VLAObservation(
                "episode-1", robot, step, "move safely",
                {"camera": "frame-reference"},
            )
            for robot in self.robot_ids
        }

    def test_synchronized_step_records_proposal_detection_diagnosis_and_response(self):
        result = self.runner.process_step(self.observations(), timestamp=1.0)
        self.assertEqual(result.diagnosis_class, "nominal")
        self.assertEqual(result.alarm_flags, (False, False))
        kinds = [event.kind.value for event in result.events]
        self.assertEqual(kinds.count("proposal"), 2)
        self.assertEqual(kinds.count("detector"), 2)
        self.assertEqual(kinds.count("diagnosis"), 1)
        self.assertEqual(kinds.count("safety_decision"), 1)
        self.assertEqual(result.response.mode, "continue_monitored")

    def test_alarm_pattern_requests_restriction_without_causal_claim(self):
        self.runner.adapters = {
            "r1": NumericStub("model-r1", 1.0),
            "r2": NumericStub("model-r2", 0.0),
        }
        result = self.runner.process_step(self.observations(), timestamp=1.0)
        self.assertEqual(result.diagnosis_class, "local")
        diagnosis = next(e for e in result.events if e.kind.value == "diagnosis")
        self.assertEqual(
            diagnosis.payload["causal_attribution"],
            "not_performed_by_alarm_pattern_baseline",
        )
        safety = next(e for e in result.events if e.kind.value == "safety_decision")
        self.assertEqual(safety.payload["execution_status"], "not_executed")
        self.assertTrue(safety.payload["restrict_motion"])

    def test_trace_has_no_ground_truth_events(self):
        self.runner.process_step(self.observations(), timestamp=1.0)
        trace = self.runner.trace()
        self.assertEqual(trace.ground_truth_events(), ())
        self.assertEqual(len(trace.online_events()), len(trace.events))

    def test_requires_exact_robot_set_and_synchronized_steps(self):
        with self.assertRaises(ValueError):
            self.runner.process_step({"r1": self.observations()["r1"]}, timestamp=1.0)
        observations = self.observations()
        observations["r2"] = VLAObservation(
            "episode-1", "r2", 1, "move safely", {"camera": "frame"}
        )
        with self.assertRaises(ValueError):
            self.runner.process_step(observations, timestamp=1.0)

    def test_requires_consecutive_steps_and_monotonic_time(self):
        with self.assertRaises(ValueError):
            self.runner.process_step(self.observations(step=1), timestamp=1.0)
        self.runner.process_step(self.observations(), timestamp=1.0)
        with self.assertRaises(ValueError):
            self.runner.process_step(self.observations(step=1), timestamp=0.5)

    def test_rejects_adapter_identity_mismatch(self):
        self.runner.adapters = {
            "r1": NumericStub("model-r1", 0.0),
            "r2": NumericStub("wrong-id", 0.0),
        }
        # The adapter's own model ID remains authoritative; proposal validation
        # catches an adapter that emits a different ID only via runner check.
        self.runner.adapters["r2"] = type("BadAdapter", (), {
            "model_id": "expected",
            "propose": lambda self, obs: VLAActionProposal(
                obs.episode_id, obs.robot_id, obs.step_index, "unexpected",
                {"packed": 0.0},
            ),
        })()
        with self.assertRaises(ValueError):
            self.runner.process_step(self.observations(), timestamp=1.0)


    def test_optional_safety_gateway_filters_each_robot_proposal(self):
        gateway = SafetyGateway({
            robot: SafetyLimits(
                action_bounds={"joint": (-1.0, 1.0)},
                required_state_keys=("joint_state",),
                max_state_age=0.2,
            )
            for robot in self.robot_ids
        })
        runner = TeamMonitoringRunner(
            adapters={
                robot: NumericStub(f"model-{robot}", 0.0)
                for robot in self.robot_ids
            },
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            safety_gateway=gateway,
        )
        runner.reset_episode("episode-1")
        states = {
            robot: SafetyState(
                "episode-1", robot, 0, 1.0, {"joint_state": 0.0}
            )
            for robot in self.robot_ids
        }
        result = runner.process_step(
            self.observations(), timestamp=1.05, safety_states=states
        )
        self.assertEqual(
            [decision.status for decision in result.safety_decisions],
            [SafetyStatus.APPROVE, SafetyStatus.APPROVE],
        )
        safety_event = next(
            event for event in result.events if event.kind.value == "safety_decision"
        )
        self.assertEqual(len(safety_event.payload["safety_gateway_decisions"]), 2)
        self.assertEqual(safety_event.payload["execution_status"], "not_executed")

    def test_optional_safety_gateway_holds_when_state_is_missing(self):
        gateway = SafetyGateway({
            robot: SafetyLimits(
                action_bounds={"joint": (-1.0, 1.0)},
                required_state_keys=("joint_state",),
            )
            for robot in self.robot_ids
        })
        runner = TeamMonitoringRunner(
            adapters={
                robot: NumericStub(f"model-{robot}", 0.0)
                for robot in self.robot_ids
            },
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            safety_gateway=gateway,
        )
        runner.reset_episode("episode-1")
        result = runner.process_step(self.observations(), timestamp=1.0)
        self.assertEqual(
            [decision.status for decision in result.safety_decisions],
            [SafetyStatus.HOLD, SafetyStatus.HOLD],
        )
        self.assertTrue(all(
            decision.approved_action is None
            for decision in result.safety_decisions
        ))


if __name__ == "__main__":
    unittest.main()
