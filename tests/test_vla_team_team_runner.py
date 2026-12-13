import unittest

from vla_team.action_anomaly import ActionProposalSample, fit_robust_action_profile
from vla_team.detectors import DetectorRecord, fit_threshold_detector
from vla_team.team_runner import TeamMonitoringRunner
from vla_team.safety_gateway import SafetyGateway, SafetyLimits, SafetyState, SafetyStatus
from vla_team.vla_interface import DeterministicStubVLA, VLAActionProposal, VLAObservation
from vla_team.image_features import RGBImageFeatureExtractor, TemporalImagePerceptionMonitor
from vla_team.feature_temporal import TemporalPerceptionProfile
from vla_team.diagnosability import (
    DiagnosisStatus, FailureHypothesis, HypothesisKind, HypothesisModel,
)
from vla_team.multichannel_diagnosis import (
    MultiChannelHypothesisModel, MultiChannelSignature,
    MultiChannelTemporalHypothesisModel,
)
from vla_team.multichannel_temporal_experiment import controlled_hypothesis_traces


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


def perception_monitor(robot_id):
    extractor = RGBImageFeatureExtractor(grid_size=1)
    profile = TemporalPerceptionProfile(
        feature_medians=(0.0,) * 9,
        feature_scales=(0.1,) * 9,
        delta_medians=(0.0,) * 9,
        delta_scales=(0.1,) * 9,
        saturation_z=8.0,
        minimum_scale=1e-6,
        training_episodes=2,
        training_transitions=4,
        feature_extractor_id=extractor.feature_extractor_id + ":cameras=top",
    )
    return TemporalImagePerceptionMonitor(extractor, profile)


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


    def perception_runner(self, camera_key="observation.images.top"):
        return TeamMonitoringRunner(
            adapters={
                robot: NumericStub(f"model-{robot}", 0.0)
                for robot in self.robot_ids
            },
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            perception_monitors={robot: perception_monitor(robot) for robot in self.robot_ids},
            perception_thresholds={robot: threshold(robot) for robot in self.robot_ids},
        )

    def image_observations(self, step, frame):
        return {
            robot: VLAObservation(
                "episode-1", robot, step, "move safely",
                {"observation.images.top": frame},
            )
            for robot in self.robot_ids
        }

    def test_temporal_perception_warms_up_then_scores_each_robot(self):
        runner = self.perception_runner()
        runner.reset_episode("episode-1")
        black = [[(0, 0, 0), (0, 0, 0)], [(0, 0, 0), (0, 0, 0)]]
        white = [[(255, 255, 255), (255, 255, 255)], [(255, 255, 255), (255, 255, 255)]]
        first = runner.process_step(self.image_observations(0, black), timestamp=1.0)
        self.assertEqual(first.perception_statuses, ("warmup", "warmup"))
        self.assertEqual(first.perception_scores, (None, None))
        self.assertEqual(first.perception_alarm_flags, (None, None))
        second = runner.process_step(self.image_observations(1, white), timestamp=2.0)
        self.assertEqual(second.perception_statuses, ("scored", "scored"))
        self.assertTrue(all(score is not None for score in second.perception_scores))
        self.assertTrue(all(isinstance(flag, bool) for flag in second.perception_alarm_flags))
        events = [e for e in second.events if e.payload.get("detector") == "rgb_temporal_perception_threshold_v0.1"]
        self.assertEqual(len(events), 2)

    def test_missing_image_is_explicitly_unavailable_not_clear(self):
        runner = self.perception_runner()
        runner.reset_episode("episode-1")
        observations = {
            robot: VLAObservation("episode-1", robot, 0, "move safely", {"camera": "opaque-ref"})
            for robot in self.robot_ids
        }
        result = runner.process_step(observations, timestamp=1.0)
        self.assertEqual(result.perception_statuses, (
            "unavailable_missing_camera_frames", "unavailable_missing_camera_frames"
        ))
        self.assertEqual(result.perception_alarm_flags, (None, None))

    def test_perception_monitor_robot_ids_must_match(self):
        with self.assertRaises(ValueError):
            TeamMonitoringRunner(
                adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
                profiles={robot: profile(robot) for robot in self.robot_ids},
                thresholds={robot: threshold(robot) for robot in self.robot_ids},
                action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
                perception_monitors={"r1": perception_monitor("r1")},
                perception_thresholds={"r1": threshold("r1")},
            )

    def test_episode_reset_reinitializes_temporal_perception_warmup(self):
        runner = self.perception_runner()
        runner.reset_episode("episode-1")
        frame = [[(10, 10, 10), (10, 10, 10)], [(10, 10, 10), (10, 10, 10)]]
        runner.process_step(self.image_observations(0, frame), timestamp=1.0)
        runner.reset_episode("episode-2")
        observations = {
            robot: VLAObservation("episode-2", robot, 0, "move safely", {"observation.images.top": frame})
            for robot in self.robot_ids
        }
        result = runner.process_step(observations, timestamp=2.0)
        self.assertEqual(result.perception_statuses, ("warmup", "warmup"))


    def diagnosis_model(self, ambiguous=False):
        hypotheses = (
            FailureHypothesis("nominal", HypothesisKind.NOMINAL),
            FailureHypothesis("local-r1", HypothesisKind.FAULT_LOCAL, ("r1",)),
            FailureHypothesis("local-r2", HypothesisKind.FAULT_LOCAL, ("r2",)),
            FailureHypothesis("common", HypothesisKind.COMMON_CAUSE),
        )
        traces = {
            "nominal": frozenset({((False, False),)}),
            "local-r1": frozenset({((True, False),)}),
            "local-r2": frozenset({((False, True),)}),
            "common": frozenset({((False, False),) if ambiguous else ((True, True),)}),
        }
        return HypothesisModel(hypotheses, traces)

    def test_set_valued_diagnosis_identifies_only_unique_signature(self):
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            diagnosis_model=self.diagnosis_model(),
        )
        runner.reset_episode("episode-1")
        result = runner.process_step(self.observations(), timestamp=1.0)
        self.assertEqual(result.set_valued_diagnosis.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.set_valued_diagnosis.identified_hypothesis_id, "nominal")
        event = next(e for e in result.events if e.kind.value == "diagnosis")
        self.assertEqual(event.payload["set_valued_diagnosis"]["candidate_hypothesis_ids"], ["nominal"])

    def test_set_valued_diagnosis_preserves_observational_ambiguity(self):
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            diagnosis_model=self.diagnosis_model(ambiguous=True),
        )
        runner.reset_episode("episode-1")
        result = runner.process_step(self.observations(), timestamp=1.0)
        self.assertEqual(result.set_valued_diagnosis.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(
            result.set_valued_diagnosis.candidate_hypothesis_ids,
            ("common", "nominal"),
        )
        self.assertIsNone(result.set_valued_diagnosis.identified_hypothesis_id)

    def test_missing_camera_resets_temporal_baseline(self):
        runner = self.perception_runner()
        runner.reset_episode("episode-1")
        frame = [[(10, 10, 10), (10, 10, 10)], [(10, 10, 10), (10, 10, 10)]]
        runner.process_step(self.image_observations(0, frame), timestamp=1.0)
        missing = {
            robot: VLAObservation("episode-1", robot, 1, "move safely", {})
            for robot in self.robot_ids
        }
        result = runner.process_step(missing, timestamp=2.0)
        self.assertEqual(result.perception_statuses, (
            "unavailable_missing_camera_frames", "unavailable_missing_camera_frames"
        ))
        resumed = runner.process_step(self.image_observations(2, frame), timestamp=3.0)
        self.assertEqual(resumed.perception_statuses, ("warmup", "warmup"))
        self.assertEqual(resumed.perception_scores, (None, None))


    def multichannel_model(self, ambiguous=False, cue=True):
        robot_ids = tuple(sorted(self.robot_ids))
        nominal = MultiChannelSignature(
            (False, False), (None, None), cue,
            ((None, True), (False, None)),
        )
        common = MultiChannelSignature(
            (False, False), (None, None), cue,
            ((None, True), (False, None)),
        )
        local = MultiChannelSignature(
            (True, False), (None, None), cue,
            ((None, True), (False, None)),
        )
        signatures = {"nominal": frozenset({nominal}), "local-r1": frozenset({local})}
        if ambiguous:
            signatures["common-cause"] = frozenset({common})
        else:
            signatures["common-cause"] = frozenset({
                MultiChannelSignature(
                    (False, False), (None, None), not cue,
                    ((None, True), (False, None)),
                )
            })
        return MultiChannelHypothesisModel(robot_ids, signatures), nominal

    def test_multichannel_diagnosis_uses_independent_cue_and_directed_links(self):
        model, expected = self.multichannel_model()
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            multichannel_diagnosis_model=model,
        )
        runner.reset_episode("episode-1")
        result = runner.process_step(
            self.observations(), timestamp=1.0,
            independent_hazard_cue=True,
            communication_availability={("r1", "r2"): True, ("r2", "r1"): False},
        )
        self.assertEqual(result.multichannel_diagnosis.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(result.multichannel_diagnosis.identified_hypothesis_id, "nominal")
        self.assertEqual(result.multichannel_diagnosis.observed_signature, expected)
        event = next(e for e in result.events if e.kind.value == "diagnosis")
        self.assertEqual(event.payload["multichannel_diagnosis"]["channels"], [
            "action_alarm", "temporal_rgb_alarm", "independent_hazard_cue",
            "directed_communication_availability",
        ])

    def test_multichannel_diagnosis_preserves_common_cause_ambiguity(self):
        model, _ = self.multichannel_model(ambiguous=True)
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            multichannel_diagnosis_model=model,
        )
        runner.reset_episode("episode-1")
        result = runner.process_step(
            self.observations(), timestamp=1.0,
            independent_hazard_cue=True,
            communication_availability={("r1", "r2"): True, ("r2", "r1"): False},
        )
        self.assertEqual(result.multichannel_diagnosis.status, DiagnosisStatus.AMBIGUOUS)
        self.assertEqual(
            result.multichannel_diagnosis.candidate_hypothesis_ids,
            ("common-cause", "nominal"),
        )
        self.assertIsNone(result.multichannel_diagnosis.identified_hypothesis_id)

    def test_multichannel_none_is_not_collapsed_to_negative_cue(self):
        model, _ = self.multichannel_model(cue=False)
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            multichannel_diagnosis_model=model,
        )
        runner.reset_episode("episode-1")
        result = runner.process_step(
            self.observations(), timestamp=1.0,
            independent_hazard_cue=None,
            communication_availability={("r1", "r2"): True, ("r2", "r1"): False},
        )
        self.assertEqual(result.multichannel_diagnosis.status, DiagnosisStatus.UNKNOWN)

    def test_multichannel_model_requires_runner_robot_order(self):
        model, _ = self.multichannel_model()
        reversed_model = MultiChannelHypothesisModel(
            tuple(reversed(model.robot_ids)), model.allowed_signatures
        )
        with self.assertRaises(ValueError):
            TeamMonitoringRunner(
                adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
                profiles={robot: profile(robot) for robot in self.robot_ids},
                thresholds={robot: threshold(robot) for robot in self.robot_ids},
                action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
                multichannel_diagnosis_model=reversed_model,
            )


    def test_multichannel_diagnosis_receives_temporal_rgb_alarm_values(self):
        signatures = frozenset(
            MultiChannelSignature(
                (False, False), (first, second), None,
                ((None, None), (None, None)),
            )
            for first in (False, True) for second in (False, True)
        )
        model = MultiChannelHypothesisModel(
            tuple(sorted(self.robot_ids)), {"one-configured-model": signatures}
        )
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            perception_monitors={robot: perception_monitor(robot) for robot in self.robot_ids},
            perception_thresholds={robot: threshold(robot) for robot in self.robot_ids},
            multichannel_diagnosis_model=model,
        )
        runner.reset_episode("episode-1")
        frame_a = [[(0, 0, 0), (0, 0, 0)], [(0, 0, 0), (0, 0, 0)]]
        frame_b = [[(255, 255, 255), (255, 255, 255)], [(255, 255, 255), (255, 255, 255)]]
        runner.process_step(self.image_observations(0, frame_a), timestamp=1.0)
        result = runner.process_step(self.image_observations(1, frame_b), timestamp=2.0)
        self.assertEqual(result.multichannel_diagnosis.status, DiagnosisStatus.IDENTIFIED)
        self.assertEqual(
            result.multichannel_diagnosis.observed_signature.perception_alarms,
            result.perception_alarm_flags,
        )
        self.assertTrue(all(isinstance(value, bool) for value in result.perception_alarm_flags))


    def test_runner_temporal_multichannel_diagnosis_warms_up_then_keeps_ambiguity(self):
        traces = controlled_hypothesis_traces()
        model = MultiChannelTemporalHypothesisModel(
            tuple(sorted(self.robot_ids)),
            {key: frozenset({value}) for key, value in traces.items()},
        )
        runner = TeamMonitoringRunner(
            adapters={robot: NumericStub(f"model-{robot}", 0.0) for robot in self.robot_ids},
            profiles={robot: profile(robot) for robot in self.robot_ids},
            thresholds={robot: threshold(robot) for robot in self.robot_ids},
            action_mapper=lambda proposal: {"joint": proposal.action["packed"]},
            multichannel_temporal_diagnosis_model=model,
        )
        runner.reset_episode("temporal-run")
        first = runner.process_step({
            robot: VLAObservation("temporal-run", robot, 0, "task", {})
            for robot in self.robot_ids
        }, timestamp=1.0)
        second = runner.process_step({
            robot: VLAObservation("temporal-run", robot, 1, "task", {})
            for robot in self.robot_ids
        }, timestamp=2.0)
        third = runner.process_step({
            robot: VLAObservation("temporal-run", robot, 2, "task", {})
            for robot in self.robot_ids
        }, timestamp=3.0)
        self.assertIsNone(first.multichannel_temporal_diagnosis)
        self.assertIsNone(second.multichannel_temporal_diagnosis)
        self.assertEqual(
            third.multichannel_temporal_diagnosis.status, DiagnosisStatus.AMBIGUOUS
        )
        self.assertEqual(
            third.multichannel_temporal_diagnosis.candidate_hypothesis_ids,
            ("common-cause-perception", "local-communication-r1-to-r2", "nominal"),
        )
        diagnosis_event = next(e for e in third.events if e.kind.value == "diagnosis")
        self.assertEqual(
            diagnosis_event.payload["multichannel_temporal_diagnosis"]["required_horizon"], 3
        )
        self.assertIn(
            "communication-availability",
            [e.event_id.split(":")[-1] for e in third.events],
        )


if __name__ == "__main__":
    unittest.main()
