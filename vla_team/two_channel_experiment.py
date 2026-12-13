"""Noisy two-channel perception experiment and matched baseline evaluation.

This is an offline simulator layer: ground truth is used only to sample
sensor outputs and construct separate evaluation labels. Diagnosis functions
receive only EvidenceStep records. The independent cue has its own noise and
common dropout process; it is not copied from simulator truth.
"""
from __future__ import annotations

from dataclasses import dataclass
import random

from .diagnosability import DiagnosisStatus
from .evidence_diagnosis import EvidenceStep, diagnose_temporal_evidence
from .team_simulator import SimulationTrace


@dataclass(frozen=True)
class PerceptionNoiseConfig:
    primary_sensitivity: float = 0.95
    primary_specificity: float = 0.98
    primary_common_miss_probability: float = 0.10
    independent_sensitivity: float = 0.90
    independent_specificity: float = 0.97
    independent_common_dropout_probability: float = 0.05
    independent_local_dropout_probability: float = 0.03
    seed: int = 2026

    def __post_init__(self) -> None:
        names = (
            "primary_sensitivity", "primary_specificity",
            "primary_common_miss_probability", "independent_sensitivity",
            "independent_specificity", "independent_common_dropout_probability",
            "independent_local_dropout_probability",
        )
        for name in names:
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be a probability in [0, 1]")
        if isinstance(self.seed, bool) or not isinstance(self.seed, int) or self.seed < 0:
            raise ValueError("seed must be a non-negative integer")


@dataclass(frozen=True)
class SensorEvidenceRecord:
    """Online evidence plus offline labels kept in a separate record type."""

    evidence: EvidenceStep
    actual_hazard: bool
    primary_common_miss_sampled: bool
    primary_local_miss_robots: tuple[str, ...]
    primary_false_alarm_robots: tuple[str, ...]
    independent_common_dropout_sampled: bool
    independent_local_miss_robots: tuple[str, ...]
    independent_false_alarm_robots: tuple[str, ...]
    # Offline-only label for a latent cause that suppresses both channels.
    cross_channel_common_miss_sampled: bool = False


@dataclass(frozen=True)
class SensorEvidenceTrace:
    robot_ids: tuple[str, ...]
    records: tuple[SensorEvidenceRecord, ...]
    noise_config: PerceptionNoiseConfig

    def online_dict(self) -> dict:
        return {
            "schema_version": "vla-team-two-channel-online-0.1",
            "robot_ids": list(self.robot_ids),
            "noise_config": {
                "primary_sensitivity": self.noise_config.primary_sensitivity,
                "primary_specificity": self.noise_config.primary_specificity,
                "primary_common_miss_probability": self.noise_config.primary_common_miss_probability,
                "independent_sensitivity": self.noise_config.independent_sensitivity,
                "independent_specificity": self.noise_config.independent_specificity,
                "independent_common_dropout_probability": self.noise_config.independent_common_dropout_probability,
                "independent_local_dropout_probability": self.noise_config.independent_local_dropout_probability,
                "seed": self.noise_config.seed,
            },
            "steps": [
                {
                    "step_index": r.evidence.step_index,
                    "primary_flags": list(r.evidence.primary_flags),
                    "independent_hazard_cue": r.evidence.independent_hazard_cue,
                }
                for r in self.records
            ],
            "ground_truth_included": False,
        }

    def ground_truth_dict(self) -> dict:
        return {
            "schema_version": "vla-team-two-channel-ground-truth-0.1",
            "steps": [
                {
                    "step_index": r.evidence.step_index,
                    "actual_hazard": r.actual_hazard,
                    "primary_common_miss_sampled": r.primary_common_miss_sampled,
                    "primary_local_miss_robots": list(r.primary_local_miss_robots),
                    "primary_false_alarm_robots": list(r.primary_false_alarm_robots),
                    "independent_common_dropout_sampled": r.independent_common_dropout_sampled,
                    "independent_local_miss_robots": list(r.independent_local_miss_robots),
                    "independent_false_alarm_robots": list(r.independent_false_alarm_robots),
                    "cross_channel_common_miss_sampled": r.cross_channel_common_miss_sampled,
                }
                for r in self.records
            ],
        }


def simulate_two_channel_evidence(
    trace: SimulationTrace,
    config: PerceptionNoiseConfig = PerceptionNoiseConfig(),
) -> SensorEvidenceTrace:
    """Sample two noisy channels with independent random streams per episode.

    Primary common misses are sampled once per hazardous step and affect all
    robots. Residual local misses/false alarms are sampled independently per
    robot. The independent task-level cue has separate sensitivity,
    specificity, common dropout and false-positive mechanisms.
    """
    if not isinstance(trace, SimulationTrace):
        raise TypeError("trace must be a SimulationTrace")
    if not isinstance(config, PerceptionNoiseConfig):
        raise TypeError("config must be PerceptionNoiseConfig")
    rng = random.Random(config.seed)
    ids = trace.config.robot_ids
    records = []
    for truth in trace.ground_truth_steps:
        hazard = truth.actual_hazard
        common_miss = hazard and rng.random() < config.primary_common_miss_probability
        flags = []
        local_misses = []
        false_alarms = []
        for robot in ids:
            if hazard:
                detected = False if common_miss else rng.random() < config.primary_sensitivity
                if not detected and not common_miss:
                    local_misses.append(robot)
            else:
                detected = rng.random() < (1.0 - config.primary_specificity)
                if detected:
                    false_alarms.append(robot)
            flags.append(bool(detected))

        cue_dropout = rng.random() < config.independent_common_dropout_probability
        independent_local_misses = []
        independent_false_alarms = []
        if cue_dropout:
            cue = None
        else:
            cue_votes = []
            for robot in ids:
                if hazard:
                    local_dropout = rng.random() < config.independent_local_dropout_probability
                    detected = (not local_dropout) and (rng.random() < config.independent_sensitivity)
                    if not detected:
                        independent_local_misses.append(robot)
                else:
                    detected = rng.random() < (1.0 - config.independent_specificity)
                    if detected:
                        independent_false_alarms.append(robot)
                cue_votes.append(bool(detected))
            # Task-level cue aggregates separate per-robot evidence sensors.
            cue = any(cue_votes)

        evidence = EvidenceStep(truth.step_index, ids, tuple(flags), cue)
        records.append(SensorEvidenceRecord(
            evidence=evidence,
            actual_hazard=hazard,
            primary_common_miss_sampled=bool(common_miss),
            primary_local_miss_robots=tuple(local_misses),
            primary_false_alarm_robots=tuple(false_alarms),
            independent_common_dropout_sampled=bool(cue_dropout),
            independent_local_miss_robots=tuple(independent_local_misses),
            independent_false_alarm_robots=tuple(independent_false_alarms),
        ))

    return SensorEvidenceTrace(ids, tuple(records), config)


def _binary_metrics(truth: list[bool], predictions: list[bool]) -> dict:
    tp = sum(t and p for t, p in zip(truth, predictions))
    tn = sum((not t) and (not p) for t, p in zip(truth, predictions))
    fp = sum((not t) and p for t, p in zip(truth, predictions))
    fn = sum(t and (not p) for t, p in zip(truth, predictions))
    return {
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "tpr": tp / (tp + fn) if tp + fn else None,
        "fpr": fp / (fp + tn) if fp + tn else None,
        "accuracy": (tp + tn) / len(truth) if truth else None,
        "miss_rate": fn / (tp + fn) if tp + fn else None,
    }


def evaluate_two_channel_experiment(
    trace: SensorEvidenceTrace,
    *,
    temporal_window: int = 3,
) -> dict:
    """Compare OR, majority, disagreement and temporal evidence on matched steps.

    Binary baselines predict hazard/no-hazard. The temporal diagnosis remains
    set-valued; its coverage/identification are reported separately and are not
    conflated with binary hazard accuracy.
    """
    if not isinstance(trace, SensorEvidenceTrace):
        raise TypeError("trace must be SensorEvidenceTrace")
    if isinstance(temporal_window, bool) or not isinstance(temporal_window, int) or temporal_window < 1:
        raise ValueError("temporal_window must be a positive integer")
    records = trace.records
    if not records:
        raise ValueError("trace must contain at least one record")
    truth = [r.actual_hazard for r in records]
    or_pred, majority_pred, disagreement_pred = [], [], []
    for record in records:
        flags = record.evidence.primary_flags
        votes = sum(flags)
        or_pred.append(votes > 0)
        majority_pred.append(votes > len(flags) / 2)
        disagreement_pred.append(0 < votes < len(flags))

    temporal_results = []
    temporal_truth_covered = 0
    for end in range(temporal_window - 1, len(records)):
        window = tuple(r.evidence for r in records[end - temporal_window + 1:end + 1])
        result = diagnose_temporal_evidence(window)
        temporal_results.append(result)
        # A positive cue is compatible with actual hazard; no-cue windows are
        # deliberately not scored as safe/clear.
        if truth[end] and result.status is not DiagnosisStatus.UNKNOWN:
            temporal_truth_covered += int(
                any(x in result.candidate_hypothesis_ids for x in (
                    "common_cause_miss", "multiple_local_miss:all",
                    "local_miss:" + ",".join(trace.robot_ids),
                    "nominal_hazard_detected",
                ))
            )

    return {
        "steps": len(records),
        "matched_binary_baselines": {
            "primary_or": _binary_metrics(truth, or_pred),
            "primary_majority": _binary_metrics(truth, majority_pred),
            "primary_disagreement": _binary_metrics(truth, disagreement_pred),
            "independent_cue": _binary_metrics(
                [r.actual_hazard for r in records if r.evidence.independent_hazard_cue is not None],
                [r.evidence.independent_hazard_cue is True for r in records if r.evidence.independent_hazard_cue is not None],
            ),
        },
        "temporal_set_valued_diagnosis": {
            "window_size": temporal_window,
            "windows": len(temporal_results),
            "identified_fraction": (
                sum(r.status is DiagnosisStatus.IDENTIFIED for r in temporal_results) / len(temporal_results)
                if temporal_results else None
            ),
            "ambiguous_fraction": (
                sum(r.status is DiagnosisStatus.AMBIGUOUS for r in temporal_results) / len(temporal_results)
                if temporal_results else None
            ),
            "unknown_fraction": (
                sum(r.status is DiagnosisStatus.UNKNOWN for r in temporal_results) / len(temporal_results)
                if temporal_results else None
            ),
            "persistent_corroboration_fraction": (
                sum(r.persistent_corroboration for r in temporal_results) / len(temporal_results)
                if temporal_results else None
            ),
            "hazard_truth_compatible_windows": temporal_truth_covered,
        },
        "interpretation": (
            "Binary baselines share identical time steps and hazard labels. "
            "Temporal diagnosis is set-valued and its identification statistics "
            "are reported separately; they are not binary accuracy."
        ),
    }
