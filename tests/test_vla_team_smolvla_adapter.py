import unittest
from vla_team.smolvla_adapter import LeRobotSmolVLAAdapter
from vla_team.vla_interface import VLAObservation


class FakeTensor:
    shape = (1, 2, 3)
    def detach(self): return self
    def cpu(self): return self
    def tolist(self): return [[[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]]


class FakePolicy:
    def __init__(self):
        self.eval_called = False
        self.received = None
    def eval(self): self.eval_called = True
    def select_action(self, batch):
        self.received = batch
        return FakeTensor()


class SmolVLAAdapterTests(unittest.TestCase):
    def test_adapter_returns_proposal_not_execution(self):
        policy = FakePolicy()
        adapter = LeRobotSmolVLAAdapter(policy, lambda obs: {"observation.state": [0.0]})
        obs = VLAObservation("ep", "robot-1", 0, "pick object", {"rgb": object()})
        proposal = adapter.propose(obs)
        self.assertTrue(policy.eval_called)
        self.assertEqual(proposal.model_id, "lerobot-smolvla:lerobot/smolvla_base")
        self.assertEqual(proposal.action["action_shape"], "1x2x3")
        self.assertEqual(len(proposal.action["action_chunk"]), 6)
        self.assertIsNotNone(policy.received)

    def test_rejects_non_finite_action(self):
        class BadPolicy(FakePolicy):
            def select_action(self, batch): return [[float("nan")]]
        adapter = LeRobotSmolVLAAdapter(BadPolicy(), lambda obs: {"state": [0.0]})
        obs = VLAObservation("ep", "r1", 0, "task", {})
        with self.assertRaises(ValueError):
            adapter.propose(obs)


if __name__ == "__main__":
    unittest.main()
