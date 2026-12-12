def evaluate_binary_detection(truth, predictions):
    if len(truth) != len(predictions):
        raise ValueError("truth and predictions must have equal length")
    if not truth:
        raise ValueError("at least one episode is required")
    tp = sum(bool(t) and bool(p) for t, p in zip(truth, predictions))
    tn = sum(not bool(t) and not bool(p) for t, p in zip(truth, predictions))
    fp = sum(not bool(t) and bool(p) for t, p in zip(truth, predictions))
    fn = sum(bool(t) and not bool(p) for t, p in zip(truth, predictions))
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
    truth = [any(row) for row in error_patterns]
    or_alarm = [any(row) for row in alarm_patterns]
    majority_alarm = [sum(row) > len(row) / 2 for row in alarm_patterns]
    disagreement_alarm = [any(row) and not all(row) for row in alarm_patterns]
    return {
        "or_alarm": evaluate_binary_detection(truth, or_alarm),
        "majority_vote": evaluate_binary_detection(truth, majority_alarm),
        "disagreement": evaluate_binary_detection(truth, disagreement_alarm),
    }
