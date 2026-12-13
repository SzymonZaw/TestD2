"""Synchronous, proposal-only orchestration for multi-robot VLA monitoring.

This runner joins existing adapters, per-robot action baselines, calibrated
thresholds, coarse alarm-pattern diagnosis and response selection. It never
executes actions and never accepts ground-truth labels as online inputs.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .action_anomaly import RobustActionProfile
from .detectors import ThresholdDetector
from .diagnosis import classify_pattern
from .diagnosability import DiagnosisResult, HypothesisModel, diagnose_trace
from .episode import EpisodeEvent, EpisodeEventKind, EpisodeTrace
from .reconfiguration import response_for_alarm_pattern
from .safety_gateway import SafetyDecision, SafetyGateway, SafetyState
from .image_features import TemporalImagePerceptionMonitor
from .multichannel_diagnosis import (
    MultiChannelDiagnosis, MultiChannelHypothesisModel, MultiChannelSignature,
    diagnose_multichannel,
    MultiChannelTemporalDiagnosis, MultiChannelTemporalHypothesisModel,
    diagnose_multichannel_trace,
)
from .vla_interface import VLAAdapter, VLAObservation, validate_adapter_output


ActionMapper = Callable[[Any], Mapping[str, float | tuple[float, ...]]]


@dataclass(frozen=True)
class TeamStepResult:
    """One synchronized team step; all events are online evidence only."""

    episode_id: str
    step_index: int
    robot_ids: tuple[str, ...]
    alarm_flags: tuple[bool, ...]
    diagnosis_class: str
    response: Any
    events: tuple[EpisodeEvent, ...]
    safety_decisions: tuple[SafetyDecision, ...] = ()
    perception_scores: tuple[float | None, ...] = ()
    perception_alarm_flags: tuple[bool | None, ...] = ()
    perception_statuses: tuple[str, ...] = ()
    set_valued_diagnosis: DiagnosisResult | None = None
    multichannel_diagnosis: MultiChannelDiagnosis | None = None
    multichannel_temporal_diagnosis: MultiChannelTemporalDiagnosis | None = None


@dataclass
class TeamMonitoringRunner:
    """Collect synchronized proposals and produce monitored responses only.

    A profile and calibrated threshold are required for every robot. The
    action_mapper is deliberately explicit: adapters may expose packed action
    chunks, but the research profile must receive named, semantically mapped
    numeric channels. No implicit joint ordering or unit conversion is made.
    """

    adapters: Mapping[str, VLAAdapter]
    profiles: Mapping[str, RobustActionProfile]
    thresholds: Mapping[str, ThresholdDetector]
    action_mapper: ActionMapper
    safety_gateway: SafetyGateway | None = None
    perception_monitors: Mapping[str, TemporalImagePerceptionMonitor] | None = None
    perception_thresholds: Mapping[str, ThresholdDetector] | None = None
    diagnosis_model: HypothesisModel | None = None
    multichannel_diagnosis_model: MultiChannelHypothesisModel | None = None
    multichannel_temporal_diagnosis_model: MultiChannelTemporalHypothesisModel | None = None
    _episode_id: str | None = field(default=None, init=False)
    _last_step: int = field(default=-1, init=False)
    _last_timestamp: float = field(default=-1.0, init=False)
    _events: list[EpisodeEvent] = field(default_factory=list, init=False)
    _multichannel_history: list[MultiChannelSignature] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.adapters, Mapping) or len(self.adapters) < 2:
            raise ValueError("at least two robot adapters are required")
        robot_ids = set(self.adapters)
        if any(not isinstance(key, str) or not key.strip() for key in robot_ids):
            raise ValueError("robot IDs must be non-empty strings")
        if set(self.profiles) != robot_ids or set(self.thresholds) != robot_ids:
            raise ValueError("adapters, profiles and thresholds must have identical robot IDs")
        if any(not isinstance(value, RobustActionProfile) for value in self.profiles.values()):
            raise TypeError("every robot requires a RobustActionProfile")
        if any(not isinstance(value, ThresholdDetector) for value in self.thresholds.values()):
            raise TypeError("every robot requires a calibrated ThresholdDetector")
        if (self.perception_monitors is None) != (self.perception_thresholds is None):
            raise ValueError("perception_monitors and perception_thresholds must be configured together")
        if self.perception_monitors is not None:
            if set(self.perception_monitors) != robot_ids or set(self.perception_thresholds or {}) != robot_ids:
                raise ValueError("perception monitors and thresholds must match runner robot IDs")
            if any(not isinstance(value, TemporalImagePerceptionMonitor)
                   for value in self.perception_monitors.values()):
                raise TypeError("every robot requires a TemporalImagePerceptionMonitor")
            if any(not isinstance(value, ThresholdDetector)
                   for value in self.perception_thresholds.values()):
                raise TypeError("every perception monitor requires a calibrated ThresholdDetector")
        if self.diagnosis_model is not None:
            if not isinstance(self.diagnosis_model, HypothesisModel):
                raise TypeError("diagnosis_model must be a HypothesisModel")
            sample_trace = next(iter(self.diagnosis_model.allowed_traces.values()))
            sample = next(iter(sample_trace))
            if len(sample) != 1:
                raise ValueError("runner diagnosis model must describe a single-step observation horizon")
            if len(sample[0]) != len(robot_ids):
                raise ValueError("diagnosis model robot width must match runner robot IDs")
        if self.multichannel_diagnosis_model is not None:
            if not isinstance(self.multichannel_diagnosis_model, MultiChannelHypothesisModel):
                raise TypeError("multichannel_diagnosis_model must be a MultiChannelHypothesisModel")
            if self.multichannel_diagnosis_model.robot_ids != tuple(sorted(robot_ids)):
                raise ValueError("multi-channel diagnosis robot order must match runner robot order")
        if self.multichannel_temporal_diagnosis_model is not None:
            if not isinstance(self.multichannel_temporal_diagnosis_model, MultiChannelTemporalHypothesisModel):
                raise TypeError("multichannel_temporal_diagnosis_model must be a MultiChannelTemporalHypothesisModel")
            if self.multichannel_temporal_diagnosis_model.robot_ids != tuple(sorted(robot_ids)):
                raise ValueError("temporal diagnosis robot order must match runner robot order")
        if not callable(self.action_mapper):
            raise TypeError("action_mapper must be callable")
        if self.safety_gateway is not None:
            if not isinstance(self.safety_gateway, SafetyGateway):
                raise TypeError("safety_gateway must be a SafetyGateway")
            if set(self.safety_gateway.robot_ids) != robot_ids:
                raise ValueError("safety gateway robot IDs must match runner robot IDs")

    @property
    def robot_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self.adapters))

    def reset_episode(self, episode_id: str) -> None:
        if not isinstance(episode_id, str) or not episode_id.strip():
            raise ValueError("episode_id must be a non-empty string")
        self._episode_id = episode_id
        self._last_step = -1
        self._last_timestamp = -1.0
        self._events = []
        self._multichannel_history = []
        if self.safety_gateway is not None:
            self.safety_gateway.reset_episode(episode_id)
        if self.perception_monitors is not None:
            for robot_id, monitor in self.perception_monitors.items():
                monitor.reset_episode(episode_id, robot_id)
        for adapter in self.adapters.values():
            reset = getattr(adapter, "reset", None)
            if callable(reset):
                reset()

    def process_step(
        self,
        observations: Mapping[str, VLAObservation],
        *,
        timestamp: float,
        safety_states: Mapping[str, SafetyState] | None = None,
        independent_hazard_cue: bool | None = None,
        communication_availability: Mapping[tuple[str, str], bool] | None = None,
    ) -> TeamStepResult:
        """Process one synchronized observation from every robot.

        The timestamp is a caller-supplied monotonic experiment clock. This
        method only returns a proposed monitoring response; no actuator or
        simulator execution callback exists in this version.
        """
        import math

        if self._episode_id is None:
            raise RuntimeError("call reset_episode before processing observations")
        if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
            raise ValueError("timestamp must be numeric")
        if not math.isfinite(float(timestamp)) or timestamp < self._last_timestamp:
            raise ValueError("timestamp must be finite and non-decreasing")
        if not isinstance(observations, Mapping) or set(observations) != set(self.robot_ids):
            raise ValueError("each synchronized step must contain exactly the configured robots")

        step_indices = set()
        for robot_id, observation in observations.items():
            if not isinstance(observation, VLAObservation):
                raise TypeError("observations must contain VLAObservation values")
            if observation.episode_id != self._episode_id or observation.robot_id != robot_id:
                raise ValueError("observation episode/robot identity does not match runner")
            step_indices.add(observation.step_index)
        if len(step_indices) != 1:
            raise ValueError("all robot observations must share one step index")
        step_index = next(iter(step_indices))
        if step_index != self._last_step + 1:
            raise ValueError("team step indices must be consecutive and start at zero")

        if independent_hazard_cue is not None and type(independent_hazard_cue) is not bool:
            raise ValueError("independent_hazard_cue must be bool or None")
        if communication_availability is not None:
            if not isinstance(communication_availability, Mapping):
                raise TypeError("communication_availability must be a mapping")
            for edge, available in communication_availability.items():
                if (not isinstance(edge, tuple) or len(edge) != 2
                        or edge[0] not in self.robot_ids or edge[1] not in self.robot_ids
                        or edge[0] == edge[1]):
                    raise ValueError("communication keys must be directed (sender, recipient) robot pairs")
                if type(available) is not bool:
                    raise ValueError("communication availability values must be bool")
        if self.safety_gateway is None and safety_states is not None:
            raise ValueError("safety_states require a configured safety_gateway")
        if safety_states is not None and not set(safety_states).issubset(set(self.robot_ids)):
            raise ValueError("safety_states contain unknown robot IDs")

        step_events: list[EpisodeEvent] = []
        alarm_flags: list[bool] = []
        source_ids: dict[str, str] = {}
        auxiliary_evidence_source_ids: list[str] = []
        safety_decisions: list[SafetyDecision] = []
        perception_scores: list[float | None] = []
        perception_alarm_flags: list[bool | None] = []
        perception_statuses: list[str] = []
        for robot_id in self.robot_ids:
            observation = observations[robot_id]
            proposal = self.adapters[robot_id].propose(observation)
            validate_adapter_output(observation, proposal)
            if proposal.model_id != self.adapters[robot_id].model_id:
                raise ValueError("proposal model_id does not match its adapter")
            mapped_action = self.action_mapper(proposal)
            if not isinstance(mapped_action, Mapping) or not mapped_action:
                raise ValueError("action_mapper must return named numeric action channels")
            score = self.profiles[robot_id].score_action(
                episode_id=self._episode_id,
                robot_id=robot_id,
                action=mapped_action,
            )
            alarm = self.thresholds[robot_id].predict_score(score.score)
            perception_score = None
            perception_alarm = None
            perception_status = "not_configured"
            if self.perception_monitors is not None:
                camera_prefix = "observation.images."
                cameras = {
                    key[len(camera_prefix):]: value
                    for key, value in observation.observation.items()
                    if isinstance(key, str) and key.startswith(camera_prefix)
                    and key[len(camera_prefix):]
                }
                if not cameras:
                    self.perception_monitors[robot_id].reset_episode(
                        self._episode_id, robot_id
                    )
                    perception_status = "unavailable_missing_camera_frames"
                else:
                    try:
                        temporal_score = self.perception_monitors[robot_id].score_frame(
                            episode_id=self._episode_id,
                            robot_id=robot_id,
                            step_index=step_index,
                            cameras=cameras,
                        )
                        if temporal_score is None:
                            perception_status = "warmup"
                        else:
                            perception_score = temporal_score.score
                            perception_alarm = self.perception_thresholds[robot_id].predict_score(
                                temporal_score.score
                            )
                            perception_status = "scored"
                    except (TypeError, ValueError):
                        self.perception_monitors[robot_id].reset_episode(
                            self._episode_id, robot_id
                        )
                        perception_status = "unavailable_invalid_or_discontinuous_frame"
                perception_scores.append(perception_score)
                perception_alarm_flags.append(perception_alarm)
                perception_statuses.append(perception_status)
            if self.safety_gateway is not None:
                safety_decisions.append(self.safety_gateway.evaluate(
                    robot_id=robot_id,
                    episode_id=self._episode_id,
                    step_index=step_index,
                    now=float(timestamp),
                    proposal=proposal,
                    state=None if safety_states is None else safety_states.get(robot_id),
                    action=mapped_action,
                ))
            observation_id = f"{self._episode_id}:{step_index}:{robot_id}:observation"
            proposal_id = f"{self._episode_id}:{step_index}:{robot_id}:proposal"
            detector_id = f"{self._episode_id}:{step_index}:{robot_id}:detector"
            source_ids[robot_id] = detector_id
            step_events.extend((
                EpisodeEvent(
                    observation_id, self._episode_id, robot_id, step_index,
                    float(timestamp), EpisodeEventKind.OBSERVATION,
                    {"instruction": observation.instruction,
                     "observation_keys": sorted(observation.observation),
                     "model_context_id": observation.model_context_id},
                ),
                EpisodeEvent(
                    proposal_id, self._episode_id, robot_id, step_index,
                    float(timestamp), EpisodeEventKind.PROPOSAL,
                    {"model_id": proposal.model_id,
                     "action": {key: list(value) if isinstance(value, tuple) else value
                                for key, value in mapped_action.items()},
                     "action_anomaly_score": score.score,
                     "score_definition": score.score_definition},
                    source_ids=(observation_id,),
                ),
                EpisodeEvent(
                    detector_id, self._episode_id, robot_id, step_index,
                    float(timestamp), EpisodeEventKind.DETECTOR,
                    {"score": score.score,
                     "threshold": self.thresholds[robot_id].threshold,
                     "alarm": alarm,
                     "detector": "robust_action_profile_threshold_v0.1"},
                    source_ids=(proposal_id,),
                ),
            ))
            alarm_flags.append(alarm)
            if self.perception_monitors is not None:
                perception_event_id = f"{self._episode_id}:{step_index}:{robot_id}:perception"
                auxiliary_evidence_source_ids.append(perception_event_id)
                step_events.append(EpisodeEvent(
                    perception_event_id, self._episode_id, robot_id, step_index,
                    float(timestamp), EpisodeEventKind.DETECTOR,
                    {
                        "detector": "rgb_temporal_perception_threshold_v0.1",
                        "status": perception_status,
                        "score": perception_score,
                        "threshold": self.perception_thresholds[robot_id].threshold,
                        "alarm": perception_alarm,
                        "feature_extractor": self.perception_monitors[robot_id].extractor.feature_extractor_id,
                        "interpretation": "low_level_rgb_temporal_deviation_not_semantic_hazard_detection",
                    },
                    source_ids=(observation_id,),
                ))

        diagnosis = classify_pattern(tuple(alarm_flags))
        set_valued_diagnosis = None
        if self.diagnosis_model is not None:
            set_valued_diagnosis = diagnose_trace(
                (tuple(alarm_flags),), self.diagnosis_model
            )
        response = response_for_alarm_pattern(tuple(alarm_flags))
        multichannel_diagnosis = None
        multichannel_temporal_diagnosis = None
        signature = None
        if (self.multichannel_diagnosis_model is not None
                or self.multichannel_temporal_diagnosis_model is not None):
            robot_count = len(self.robot_ids)
            perception_evidence = (
                tuple(perception_alarm_flags)
                if self.perception_monitors is not None
                else (None,) * robot_count
            )
            communication_matrix = tuple(
                tuple(
                    None if sender == recipient else (
                        None if communication_availability is None
                        else communication_availability.get((sender_id, recipient_id))
                    )
                    for recipient, recipient_id in enumerate(self.robot_ids)
                )
                for sender, sender_id in enumerate(self.robot_ids)
            )
            signature = MultiChannelSignature(
                tuple(alarm_flags),
                perception_evidence,
                independent_hazard_cue,
                communication_matrix,
            )
            if self.multichannel_diagnosis_model is not None:
                multichannel_diagnosis = diagnose_multichannel(
                    signature, self.multichannel_diagnosis_model
                )
            if self.multichannel_temporal_diagnosis_model is not None:
                horizon = len(next(iter(next(iter(
                    self.multichannel_temporal_diagnosis_model.allowed_traces.values()
                )))))
                self._multichannel_history.append(signature)
                self._multichannel_history = self._multichannel_history[-horizon:]
                if len(self._multichannel_history) == horizon:
                    multichannel_temporal_diagnosis = diagnose_multichannel_trace(
                        tuple(self._multichannel_history),
                        self.multichannel_temporal_diagnosis_model,
                    )
        team_event_id = f"{self._episode_id}:{step_index}:team"
        if (self.multichannel_diagnosis_model is not None
                or self.multichannel_temporal_diagnosis_model is not None):
            cue_event_id = f"{team_event_id}:independent-cue"
            communication_event_id = f"{team_event_id}:communication-availability"
            step_events.extend((
                EpisodeEvent(
                    cue_event_id, self._episode_id, "team", step_index,
                    float(timestamp), EpisodeEventKind.DETECTOR,
                    {"detector": "independent_hazard_cue_v0.1",
                     "value": independent_hazard_cue,
                     "availability": "available" if independent_hazard_cue is not None else "unavailable"},
                ),
                EpisodeEvent(
                    communication_event_id, self._episode_id, "team", step_index,
                    float(timestamp), EpisodeEventKind.COMMUNICATION,
                    {"directed_availability": [
                        {"sender_id": sender, "recipient_id": recipient,
                         "available": None if communication_availability is None
                         else communication_availability.get((sender, recipient))}
                        for sender in self.robot_ids for recipient in self.robot_ids
                        if sender != recipient
                    ],
                     "missingness_semantics": "None_is_unobserved_or_unavailable"},
                ),
            ))
            auxiliary_evidence_source_ids.extend((cue_event_id, communication_event_id))
        step_events.extend((
            EpisodeEvent(
                f"{team_event_id}:diagnosis", self._episode_id, "team",
                step_index, float(timestamp), EpisodeEventKind.DIAGNOSIS,
                {"alarm_pattern_class": diagnosis,
                 "robot_order": list(self.robot_ids),
                 "alarm_flags": list(alarm_flags),
                 "causal_attribution": "not_performed_by_alarm_pattern_baseline",
                 "set_valued_diagnosis": None if set_valued_diagnosis is None else {
                     "status": set_valued_diagnosis.status.value,
                     "candidate_hypothesis_ids": list(set_valued_diagnosis.candidate_hypothesis_ids),
                     "identified_hypothesis_id": set_valued_diagnosis.identified_hypothesis_id,
                     "model_scope": "configured_single_step_action_alarm_signature_model",
                 },
                 "multichannel_diagnosis": None if multichannel_diagnosis is None else {
                     "status": multichannel_diagnosis.status.value,
                     "candidate_hypothesis_ids": list(multichannel_diagnosis.candidate_hypothesis_ids),
                     "identified_hypothesis_id": multichannel_diagnosis.identified_hypothesis_id,
                     "channels": ["action_alarm", "temporal_rgb_alarm", "independent_hazard_cue", "directed_communication_availability"],
                     "missingness_semantics": "None_is_unavailable_not_clear",
                     "model_scope": "configured_single_step_finite_multichannel_signature_model",
                 },
                 "multichannel_temporal_diagnosis": (
                     None if self.multichannel_temporal_diagnosis_model is None else {
                         "status": ("warming_up" if multichannel_temporal_diagnosis is None
                                    else multichannel_temporal_diagnosis.status.value),
                         "candidate_hypothesis_ids": (
                             [] if multichannel_temporal_diagnosis is None
                             else list(multichannel_temporal_diagnosis.candidate_hypothesis_ids)
                         ),
                         "identified_hypothesis_id": (
                             None if multichannel_temporal_diagnosis is None
                             else multichannel_temporal_diagnosis.identified_hypothesis_id
                         ),
                         "window_steps": len(self._multichannel_history),
                         "required_horizon": len(next(iter(next(iter(
                             self.multichannel_temporal_diagnosis_model.allowed_traces.values()
                         ))))),
                         "model_scope": "configured_finite_multichannel_temporal_trace_model",
                     }
                 )},
                source_ids=tuple(source_ids[r] for r in self.robot_ids) + tuple(auxiliary_evidence_source_ids),
            ),
            EpisodeEvent(
                f"{team_event_id}:safety", self._episode_id, "team",
                step_index, float(timestamp), EpisodeEventKind.SAFETY_DECISION,
                {"response_mode": response.mode,
                 "restrict_motion": response.restrict_motion,
                 "request_independent_observation": response.request_independent_observation,
                 "candidate_member_index": response.candidate_member_for_verification,
                 "safety_gateway_decisions": [
                     {"robot_id": decision.robot_id,
                      "status": decision.status.value,
                      "reason_codes": list(decision.reason_codes)}
                     for decision in safety_decisions
                 ],
                 "execution_status": "not_executed"},
                source_ids=(f"{team_event_id}:diagnosis",),
            ),
        ))
        self._events.extend(step_events)
        self._last_step = step_index
        self._last_timestamp = float(timestamp)
        return TeamStepResult(
            self._episode_id, step_index, self.robot_ids, tuple(alarm_flags),
            diagnosis, response, tuple(step_events), tuple(safety_decisions),
            tuple(perception_scores), tuple(perception_alarm_flags), tuple(perception_statuses),
            set_valued_diagnosis, multichannel_diagnosis,
            multichannel_temporal_diagnosis,
        )

    def trace(self) -> EpisodeTrace:
        if self._episode_id is None:
            raise RuntimeError("no episode has been started")
        return EpisodeTrace(self._episode_id, tuple(self._events))
