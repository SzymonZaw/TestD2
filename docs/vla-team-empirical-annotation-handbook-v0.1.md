# Independent annotation handbook v0.1

## Scope and blinding

Annotate paired inference episodes without using detector alarms or the
hypothesis/condition label to decide whether an error occurred. Annotators
should be blinded to model identity and experimental condition where feasible.
Use two independent annotators for primary labels and an adjudicator for
disagreements. Preserve both original labels and the adjudicated result in the
study archive, even though the compact v0.1 JSONL stores the final value.

The ground-truth source must be independent of the VLA proposal and of the
monitor/detector under evaluation. Record the source precisely (for example,
"overhead-camera manual object-pose annotation, protocol v1.2"), not simply
"ground truth".

## Label definitions

### Perception error

A perception error means the model's task-relevant estimate of scene state is
wrong relative to independently annotated state (object identity, pose,
relations, occlusion, hazard presence, or other pre-registered variables).
The available SmolVLA adapter emits action proposals; it does not expose a
verified semantic scene-state estimate. Therefore the present paired trace
alone is insufficient to label perception error. Leave it null/unverified
unless a separate perception report or independently validated probe supplies
the model-side estimate and a pre-registered scoring rule.

### Action error

An action error means the proposed action is invalid under a pre-registered
task-specific action validity protocol, given the independently annotated
state and task. Do not equate disagreement with the demonstration action to
error: manipulation tasks are multimodal and multiple action chunks may be
valid. Before annotation, define action channel order, units, chunk timing,
validity tolerances, safety constraints, and how partial/alternative valid
actions are handled. If these cannot be established, leave action error null.

The dataset's reference action is a demonstration label, not a physical
execution record and not necessarily the unique valid action. The trace
contains it separately for audit, not as an automatic error label.

### Execution error

An execution error concerns what the robot/simulator actually did after an
action was sent: tracking failure, actuator deviation, collision, missed
grasp, or other defined execution outcome. Offline proposal traces have no
actuation, so execution error is not observable and must remain null. A future
closed-loop study needs synchronized command logs, robot state/force/vision
telemetry, and independent outcome labels.

## Verification status

- `unverified`: blank template, insufficient evidence, or not yet reviewed.
- `provisional`: an annotator proposed a label but independent review is
  incomplete; excluded from the primary correlation estimate.
- `verified`: target definition and source are satisfied, independent review
  and adjudication are complete, and the final binary value is defensible.

Use `value: null` whenever evidence is unavailable or ambiguous. Never encode
unobservable as `false`.

## Workflow

1. Freeze task/condition definitions, dataset and checkpoint revisions, target
   definitions, and the annotation manual before inspecting model outputs.
2. Capture paired traces with
   `scripts/run_paired_smolvla_capture.py`.
3. Generate blank episode-level templates:
   `python scripts/create_empirical_annotation_templates.py --input results/paired-smolvla-traces.jsonl --output data/annotation-templates.jsonl`.
4. Reopen original pinned dataset frames using trace dataset IDs, episode and
   frame indices. Image hashes are integrity fingerprints, not substitutes for
   the source images.
5. Annotate each robot independently. Keep unsupported categories null.
6. Have a second annotator review and adjudicate disagreements. Replace the
   placeholder source/labeler with actual provenance and mark verified only
   after the review protocol is complete.
7. Validate and analyze:
   `python scripts/run_empirical_correlation.py --input data/verified-team-episodes.jsonl --output results/empirical-error-correlation.json`.

## Important interpretation boundary

A correlation estimate for action errors is not a perception-error correlation.
A shared perturbation is not proof of a shared cause. Paired offline recordings
do not establish interaction-induced team dependence. Report the execution
mode, number of independent clusters, per-robot marginal rates, annotation
agreement, and all missing-label exclusions.
