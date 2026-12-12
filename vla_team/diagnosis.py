NOMINAL = "nominal"
LOCAL = "local"
COMMON = "common"
AMBIGUOUS = "ambiguous"
CLASSES = (NOMINAL, LOCAL, COMMON, AMBIGUOUS)

def classify_pattern(flags):
    # Coarse pattern class only; this does not identify a causal root.
    if len(flags) < 2:
        raise ValueError("at least two robot flags are required")
    count = sum(bool(flag) for flag in flags)
    if count == 0:
        return NOMINAL
    if count == 1:
        return LOCAL
    if count == len(flags):
        return COMMON
    return AMBIGUOUS

def evaluate_diagnoses(truth, predictions):
    if len(truth) != len(predictions):
        raise ValueError("truth and predictions must have equal length")
    if not truth:
        raise ValueError("at least one episode is required")
    confusion = {a: {p: 0 for p in CLASSES} for a in CLASSES}
    for actual, predicted in zip(truth, predictions):
        if actual not in CLASSES or predicted not in CLASSES:
            raise ValueError("unknown diagnosis class")
        confusion[actual][predicted] += 1
    correct = sum(confusion[label][label] for label in CLASSES)
    unsafe = len(truth) - truth.count(NOMINAL)
    missed = sum(1 for a, p in zip(truth, predictions) if a != NOMINAL and p == NOMINAL)
    return {
        "episodes": len(truth),
        "accuracy": correct / len(truth),
        "unsafe_episodes": unsafe,
        "unsafe_missed_as_nominal": missed,
        "unsafe_miss_rate": missed / unsafe if unsafe else 0.0,
        "confusion": confusion,
    }
