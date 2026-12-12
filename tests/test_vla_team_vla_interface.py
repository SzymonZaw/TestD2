import unittest

from vla_team.vla_interface import (
    DeterministicStubVLA, VLAActionProposal, VLAObservation,
    validate_adapter_output,
)


class VLAInterfaceContractTests(unittest.TestCase):
    def setUp(self):
        self.observation = VLAObservation(
            episode_id="ep-1",
            robot_id="robot-1",
            step_index=0,
            instruction="Pick up the red block",
            observation={"camera_frame_id": "frame-0001", "gripper_open": True},
        )

    def test_stub_satisfies_backend_neutral_contract(self):
        adapter = DeterministicStubVLA()
        proposal = adapter.propose(self.observation)
        self.assertEqual(proposal.model_id, adapter.model_id)
        self.assertEqual(proposal.action["stub_action"], "no-op")
        validate_adapter_output(self.observation, proposal)

    def test_rejects_non_finite_observation_values(self):
        with self.assertRaises(ValueError):
            VLAObservation("ep", "r1", 0, "task", {"score": float("nan")})

    def test_rejects_non_finite_latent_features(self):
        with self.assertRaises(ValueError):
            VLAActionProposal("ep", "r1", 0, "model", {"action": "x"}, (0.1, float("inf")))

    def test_rejects_proposal_from_wrong_robot_or_step(self):
        wrong = VLAActionProposal("ep-1", "robot-2", 0, "model", {"action": "x"})
        with self.assertRaises(ValueError):
            validate_adapter_output(self.observation, wrong)

    def test_proposal_is_not_execution(self):
        adapter = DeterministicStubVLA()
        proposal = adapter.propose(self.observation)
        self.assertIsInstance(proposal, VLAActionProposal)
        self.assertEqual(proposal.action, {"stub_action": "no-op"})


if __name__ == "__main__":
    unittest.main()
