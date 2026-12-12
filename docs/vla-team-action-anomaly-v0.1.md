# VLA action-proposal anomaly baseline v0.1

## What this implements

`vla_team.action_anomaly` consumes the backend-neutral
`VLAActionProposal` emitted by a VLA adapter. It builds a robust nominal
profile of the action channels and assigns an anomaly score to later
proposals. No robot is connected and no action is executed.

This is an output-behaviour anomaly baseline. It is **not** a perception
failure detector, a causal diagnosis, a learned safety monitor, or evidence
that the SmolVLA checkpoint is currently valid. The known SmolVLA normalization
blocker remains in force: a checkpoint that fails the normalization guard must
not be used to produce research scores.

## Score definition

For each action channel coordinate, fit the median and robust scale on
nominal training proposals only:
- primary scale: (1.4826 \cdot MAD);
- fallback when MAD is zero: (IQR / 1.349);
- final fallback: explicit positive `minimum_scale` floor.

For a new proposal, compute absolute robust z-scores. The channel score is
the maximum coordinate z-score, and the proposal score is

[
s = \min\left(1, \frac{\max_j |a_j-\tilde a_j|/r_j}{z_{sat}}\right).
]

Larger scores mean more unusual actions. The score is a heuristic anomaly
index, **not a probability**. The max operation is intentionally sensitive
to a single anomalous channel; this should be compared with alternatives in
later ablations.

Action channel names, insertion order, and dimensions must match the fitted
profile. The model rejects schema drift instead of silently reordering or
padding channels.

## Three-way data protocol

Use whole-episode splits with no episode appearing in more than one group:

1. **Nominal training:** fit robust action medians/scales. This set contains
   nominal proposals only. Labels are not part of the scoring API.
2. **Calibration:** score proposals with the frozen action profile, attach
   offline labels only after scoring, and fit the score threshold with
   `fit_threshold_detector` from `vla_team.detectors`.
3. **Test:** score with both frozen components, attach offline labels after
   scoring, then call `evaluate_threshold_detector`.

Do not tune the score definition, profile, saturation, or threshold against
the final test set. Preserve episode grouping across all robots.

## Minimal integration example

```python
from vla_team.action_anomaly import (
    ActionProposalSample, attach_offline_label, fit_robust_action_profile,
)
from vla_team.detectors import fit_threshold_detector, evaluate_threshold_detector

# These proposals must come from the VLA adapter. Only nominal training
# episodes are included here; action proposals are not executed.
training = [
    ActionProposalSample(p.episode_id, p.robot_id, p.action)
    for p in nominal_training_proposals
]
profile = fit_robust_action_profile(training)

# Calibration proposals are scored before their labels are attached.
calibration_scores = [profile.score_proposal(p) for p in calibration_proposals]
calibration_records = [
    attach_offline_label(s, failed=offline_labels[(s.episode_id, s.robot_id)],
                         split="calibration")
    for s in calibration_scores
]
threshold = fit_threshold_detector(calibration_records, target_false_positive_rate=0.05)

# The test split is touched only after both profile and threshold are frozen.
test_scores = [profile.score_proposal(p) for p in test_proposals]
test_records = [
    attach_offline_label(s, failed=offline_labels[(s.episode_id, s.robot_id)],
                         split="test")
    for s in test_scores
]
report = evaluate_threshold_detector(threshold, calibration_records, test_records)
```

The example assumes the caller has created and audited the episode-level
split manifest and has mapped offline labels by episode/robot identity.
Labels are attached only after the proposal score exists; they must never
be passed to the profile or scoring functions.

`vla_team.team_detector_eval.compare_matched_team_detectors` performs the
held-out comparison when at least two detector conditions are available. Each
condition supplies its own frozen threshold, calibration records, and test
records. The function rejects differing test episode/robot sets, differing
ground-truth labels, or different target calibration FPRs. It reports per-robot
failure/alarm marginals, TPR/FPR, empirical failure/alarm dependence, and OR,
majority, and disagreement team baselines.

Example call shape:

```python
from vla_team.team_detector_eval import compare_matched_team_detectors

comparison = compare_matched_team_detectors({
    "action_score": (action_threshold, action_calibration, action_test),
    "other_detector": (other_threshold, other_calibration, other_test),
})
```

## Fair comparison under matched marginal conditions

For a multi-robot experiment, apply the same episode-level training,
calibration, and test partitions to every robot and detector. Report each
robot's marginal TPR/FPR on the held-out set before comparing team-level
diagnosis. When studying correlated failures, use the same underlying
failure scenarios and marginal failure probabilities across detector
conditions; report empirical per-robot rates and pairwise dependence rather
than assuming the requested generator parameters were achieved exactly.

A fixed calibration FPR does not force equal TPR across detectors. Therefore:
- compare detectors at a common calibration FPR operating point;
- report the achieved held-out TPR/FPR for every robot and method;
- if a separate matched-TPR comparison is needed, choose that operating
  point using calibration data only and state the matching tolerance;
- do not claim matched competence if the achieved marginal rates fall outside
  the predeclared tolerance.

## Important limits and next work

- This score detects unusual action proposals relative to nominal action
  statistics; it can miss semantically wrong but statistically typical actions.
- It does not inspect image embeddings, attention, language grounding,
  perception confidence, or task success.
- A failed proposal label may be perception-, semantic-, action-, or
  environment-related; this baseline does not identify the stage or cause.
- The score can be sensitive to task mix, action scaling, robot embodiment,
  and policy mode. Profiles should be task/robot/checkpoint specific unless
  transfer is explicitly tested.
- The current SmolVLA checkpoint remains blocked by the normalization audit.
  Do not bypass the fail-closed guard or use its unnormalized output as valid
  action statistics.
- Next extensions should add validated latent/perception signals, temporal
  consistency, and calibrated per-robot score distributions, then compare
  those methods against this action-only baseline.
