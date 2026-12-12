import unittest

from vla_team.smolvla_adapter import LeRobotSmolVLAAdapter
from vla_team.vla_interface import VLAObservation


class FakeTensor:
    shape = (1, 2, 3)

    def detach(self):
        return self

    def cpu(self):
        return self

    def tolist(self):
        return [[[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]]


class FakePolicy:
    def __init__(self):
        self.eval_called = False
        self.received = None
        self.reset_called = False

    def eval(self):
        self.eval_called = True

    def reset(self):
        self.reset_called = True

    def select_action(self, batch):
        self.received = batch
        return FakeTensor()


class SmolVLAAdapterTests(unittest.TestCase):
    def setUp(self):
        self.observation = VLAObservation(
            "ep", "robot-1", 0, "pick object", {"rgb": object()}
        )

    def test_runs_builder_preprocessor_policy_and_postprocessor_in_order(self):
        policy = FakePolicy()
        calls = []

        def builder(obs):
            calls.append("builder")
            return {"raw_rgb": obs.observation["rgb"]}

        def preprocess(batch):
            calls.append("preprocess")
            self.assertIn("raw_rgb", batch)
            return {"observation.images.front": "processed"}

        def postprocess(action):
            calls.append("postprocess")
            return action

        adapter = LeRobotSmolVLAAdapter(
            policy, builder, preprocess, postprocess
        )
        proposal = adapter.propose(self.observation)

        self.assertTrue(policy.eval_called)
        self.assertEqual(calls, ["builder", "preprocess", "postprocess"])
        self.assertEqual(policy.received, {"observation.images.front": "processed"})
        self.assertEqual(proposal.model_id, "lerobot-smolvla:lerobot/smolvla_base")
        self.assertEqual(proposal.action["action_shape"], "1x2x3")
        self.assertEqual(len(proposal.action["action_chunk"]), 6)
        self.assertEqual(adapter.last_action_diagnostics["model_raw_output"], list(proposal.action["action_chunk"]))
        self.assertEqual(adapter.last_action_diagnostics["postprocessed_output"], list(proposal.action["action_chunk"]))

    def test_reset_forwards_episode_boundary(self):
        policy = FakePolicy()
        adapter = LeRobotSmolVLAAdapter(
            policy, lambda obs: {"raw": 1}, lambda batch: batch, lambda action: action
        )
        adapter.reset()
        self.assertTrue(policy.reset_called)

    def test_rejects_non_finite_action_after_postprocessing(self):
        class BadPolicy(FakePolicy):
            def select_action(self, batch):
                return [[float("nan")]]

        adapter = LeRobotSmolVLAAdapter(
            BadPolicy(), lambda obs: {"state": [0.0]},
            lambda batch: batch, lambda action: action
        )
        with self.assertRaises(ValueError):
            adapter.propose(self.observation)

    def test_requires_processor_callables(self):
        with self.assertRaises(TypeError):
            LeRobotSmolVLAAdapter(FakePolicy(), lambda obs: {"state": [0.0]}, None, lambda x: x)


if __name__ == "__main__":
    unittest.main()
