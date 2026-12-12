def _validate_binary_vectors(truth, predictions):
    if len(truth) != len(predictions):
        raise ValueError("truth and predictions must have equal length")
    if not truth:
        raise ValueError("at least one episode is required")
    if any(not isinstance(value, bool) for value in truth):
        raise ValueError("truth must contain bool values")
    if any(not isinstance(value, bool) for value in predictions):
        raise ValueError("predictions must contain bool values")


def evaluate_binary_detection(truth, predictions):
    _validate_binary_vectors(truth, predictions)
    tp = sum(t and p for t, p in zip(truth, predictions))
    tn = sum(not t and not p for t, p in zip(truth, predictions))
    fp = sum(not t and p for t, p in zip(truth, predictions))
    fn = sum(t and not p for t, p in zip(truth, predictions))
    return {
        "episodes": len(truth),
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "recall": tp / (tp + fn) if tp + fn else 0.0,
        "false_positive_rate": fp / (fp + tn) if fp + tn else 0.0,
        "precision": tp / (tp + fp) if tp + fp else 0.0,
    }


def compare_team_aggregators(error_patterns, alarm_patterns):
    if len(error_patterns) != len(alarm_patterns):
        raise ValueError("error_patterns and alarm_patterns must have equal length")
    if not error_patterns:
        raise ValueError("at least one episode is required")
    n_robots = len(error_patterns[0])
    if n_robots < 2:
        raise ValueError("at least two robots are required")
    for row in (*error_patterns, *alarm_patterns):
        if len(row) != n_robots or any(not isinstance(value, bool) for value in row):
            raise ValueError("all patterns must be rectangular bool vectors with equal robot count")

    truth = [any(row) for row in error_patterns]
    no_detector = [False] * len(truth)
    or_alarm = [any(row) for row in alarm_patterns]
    majority_alarm = [sum(row) > len(row) / 2 for row in alarm_patterns]
    disagreement_alarm = [any(row) and not all(row) for row in alarm_patterns]
    return {
        "no_detector": evaluate_binary_detection(truth, no_detector),
        "or_alarm": evaluate_binary_detection(truth, or_alarm),
        "majority_vote": evaluate_binary_detection(truth, majority_alarm),
        "disagreement": evaluate_binary_detection(truth, disagreement_alarm),
    }
