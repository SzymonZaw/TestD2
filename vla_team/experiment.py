import random
from dataclasses import asdict, dataclass
from .baselines import compare_team_aggregators
from .correlation import sample_correlated_errors, sample_detector_alarms
from .diagnosis import classify_pattern, evaluate_diagnoses
from .reconfiguration import response_for_alarm_pattern

@dataclass(frozen=True)
class ExperimentConfig:
    episodes: int = 10000
    n_robots: int = 3
    marginal_error_probability: float = 0.2
    correlation: float = 0.0
    detector_sensitivity: float = 0.85
    detector_false_positive_rate: float = 0.05
    seed: int = 7

    def validate(self):
        if self.episodes < 1:
            raise ValueError("episodes must be positive")
        if self.n_robots < 2:
            raise ValueError("n_robots must be at least 2")
        for name in ("marginal_error_probability", "correlation", "detector_sensitivity", "detector_false_positive_rate"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")

def run_experiment(config: ExperimentConfig):
    config.validate()
    rng = random.Random(config.seed)
    truth, predictions, error_patterns, alarm_patterns = [], [], [], []
    response_counts = {}
    error_counts = [0] * config.n_robots
    alarm_counts = [0] * config.n_robots
    all_error_count = 0
    for _ in range(config.episodes):
        errors = sample_correlated_errors(config.n_robots, config.marginal_error_probability, config.correlation, rng)
        alarms = sample_detector_alarms(errors, config.detector_sensitivity, config.detector_false_positive_rate, rng)
        error_patterns.append(errors)
        alarm_patterns.append(alarms)
        truth.append(classify_pattern(errors))
        predictions.append(classify_pattern(alarms))
        all_error_count += int(all(errors))
        for i, flag in enumerate(errors):
            error_counts[i] += int(flag)
        for i, flag in enumerate(alarms):
            alarm_counts[i] += int(flag)
        response = response_for_alarm_pattern(alarms)
        response_counts[response.mode] = response_counts.get(response.mode, 0) + 1
    return {
        "config": asdict(config),
        "model": {
            "kind": "exchangeable_bernoulli_mixture",
            "marginal_error_probability_is_controlled": True,
            "pairwise_error_correlation_parameter": config.correlation,
            "shared_draw_probability": config.correlation,
            "warning": "Synthetic baseline only; not empirical VLA evidence, a physical simulator, or safety certification."
        },
        "observed": {
            "per_robot_error_rates": [v / config.episodes for v in error_counts],
            "per_robot_alarm_rates": [v / config.episodes for v in alarm_counts],
            "all_robot_error_rate": all_error_count / config.episodes
        },
        "diagnosis": evaluate_diagnoses(truth, predictions),
        "team_aggregators": compare_team_aggregators(error_patterns, alarm_patterns),
        "response_counts": response_counts
    }
