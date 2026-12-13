import unittest

from vla_team.safety_gateway import (
    SafetyGateway, SafetyLimits, SafetyState, SafetyStatus,
)
from vla_team.vla_interface import VLAActionProposal


def make_gateway():
    gateway = SafetyGateway({
        "r1": SafetyLimits(
            action_bounds={"joint_a": (-1.0, 1.0), "gripper": (0.0, 1.0)},
            state_bounds={"joint_a": (-1.2, 1.2)},
            required_state_keys=("joint_a", "velocity"),
            max_state_age=0.2,
            max_action_delta={"joint_a": 0.5},
        ),
        "r2": SafetyLimits(
            action_bounds={"joint_a": (-1.0, 1.0), "gripper": (0.0, 1.0)},
            required_state_keys=("joint_a", "velocity"),
            max_state_age=0.2,
        ),
    })
    gateway.reset_episode("ep")
    return gateway


def proposal(robot="r1", step=0):
    return VLAActionProposal("ep", robot, step, "model-v1",
                             {"joint_a": 0.1, "gripper": 0.5})


def state(robot="r1", step=0, timestamp=1.0, values=None):
    return SafetyState("ep", robot, step, timestamp,
                       values or {"joint_a": 0.0, "velocity": 0.0})


class SafetyGatewayTests(unittest.TestCase):
    def setUp(self):
        self.gateway = make_gateway()

    def evaluate(self, *, step=0, act=None, st=None, now=1.05, robot="r1", prop=None):
        return self.gateway.evaluate(
            robot_id=robot, episode_id="ep", step_index=step, now=now,
            proposal=prop or proposal(robot, step),
            state=st if st is not None else state(robot, step),
            action=act or {"joint_a": 0.1, "gripper": 0.5},
        )

    def test_approves_only_inside_configured_envelopes(self):
        decision = self.evaluate()
        self.assertEqual(decision.status, SafetyStatus.APPROVE)
        self.assertEqual(decision.approved_action, {"joint_a": 0.1, "gripper": 0.5})
        self.assertEqual(decision.execution_status, "not_executed")

    def test_rejects_action_outside_bounds(self):
        decision = self.evaluate(act={"joint_a": 1.1, "gripper": 0.5})
        self.assertEqual(decision.status, SafetyStatus.REJECT)
        self.assertIn("action_outside_envelope", decision.reason_codes)
        self.assertIsNone(decision.approved_action)

    def test_holds_when_state_is_missing(self):
        decision = self.gateway.evaluate(
            robot_id="r1", episode_id="ep", step_index=0, now=1.0,
            proposal=proposal(), state=None,
            action={"joint_a": 0.1, "gripper": 0.5},
        )
        self.assertEqual(decision.status, SafetyStatus.HOLD)
        self.assertIn("state_unavailable", decision.reason_codes)

    def test_holds_on_stale_state(self):
        decision = self.evaluate(st=state(timestamp=0.5), now=1.0)
        self.assertEqual(decision.status, SafetyStatus.HOLD)
        self.assertIn("state_stale_or_future", decision.reason_codes)

    def test_holds_on_missing_required_state(self):
        decision = self.evaluate(st=state(values={"joint_a": 0.0}))
        self.assertEqual(decision.status, SafetyStatus.HOLD)
        self.assertIn("required_state_missing", decision.reason_codes)

    def test_rejects_state_outside_envelope(self):
        decision = self.evaluate(st=state(values={"joint_a": 2.0, "velocity": 0.0}))
        self.assertEqual(decision.status, SafetyStatus.REJECT)
        self.assertIn("state_outside_envelope", decision.reason_codes)

    def test_holds_on_wrong_proposal_identity(self):
        wrong = proposal(step=1)
        decision = self.evaluate(prop=wrong)
        self.assertEqual(decision.status, SafetyStatus.HOLD)
        self.assertIn("proposal_identity_mismatch", decision.reason_codes)

    def test_holds_on_action_schema_mismatch(self):
        decision = self.evaluate(act={"joint_a": 0.1})
        self.assertEqual(decision.status, SafetyStatus.HOLD)
        self.assertIn("action_channel_set_mismatch", decision.reason_codes)

    def test_rejects_excessive_action_delta(self):
        self.evaluate()
        decision = self.evaluate(step=1, act={"joint_a": 0.8, "gripper": 0.5},
                                 st=state(step=1, timestamp=1.1), now=1.15)
        self.assertEqual(decision.status, SafetyStatus.REJECT)
        self.assertIn("action_delta_exceeded", decision.reason_codes)

    def test_prevents_replay_after_rejection(self):
        self.evaluate(act={"joint_a": 2.0, "gripper": 0.5})
        decision = self.evaluate(step=0)
        self.assertEqual(decision.status, SafetyStatus.HOLD)
        self.assertIn("non_monotonic_or_replayed_step", decision.reason_codes)

    def test_robot_limits_are_independent(self):
        decision = self.evaluate(robot="r2")
        self.assertEqual(decision.status, SafetyStatus.APPROVE)

    def test_rejects_invalid_limit_configuration(self):
        with self.assertRaises(ValueError):
            SafetyLimits(action_bounds={"joint": (1.0, -1.0)})


if __name__ == "__main__":
    unittest.main()
