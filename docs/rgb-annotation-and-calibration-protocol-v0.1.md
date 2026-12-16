# RGB annotation and detector calibration protocol v0.1

Status: implementation and protocol available; physical annotations and empirical calibration results are not yet present in the repository.

## 1. Scope and claim boundary

This protocol creates an auditable frame-level dataset for the existing
`RedMarkerDetector`. It calibrates the **decision threshold on a pixel-fraction
score**. It does not calibrate a probability, train a semantic detector, or
validate general hazard recognition.

The target class is exactly `red_marker`: whether the task-defined red visual
marker is visibly present in the annotated camera frame. Do not label general
hazards, people, robot failures, or sensor state as this class.

The tool accepts only records marked `capture_origin="physical"`. This flag is
provided by the data producer and is not hardware attestation. Retain the
original capture manifests and acquisition logs as provenance evidence.

## 2. Capture and dataset unit

- Capture synchronized RGB from at least two physical robots, preserving
  episode ID, step index, timestamp, robot ID, camera ID and original image.
- Store lossless source frames where practical. Do not resize, crop, recolor,
  denoise or recompress frames after hashing; if a derived image is annotated,
  preserve its derivation and hash as a separate artifact.
- Keep episode boundaries intact. Adjacent frames are correlated observations,
  not independent samples.
- Keep a separate manifest mapping each frame reference to its SHA-256 digest.
- Retain the original sensor/capture JSONL and its independent channel records;
  the calibration tool evaluates RGB labels only and does not infer sensor truth.
- Do not include ground-truth labels in online traces or pass annotations to
  the online diagnosis path.

## 3. Prepare an annotation template

For each physical episode, first create a capture JSONL using the existing
`vla-team-rgb-capture-0.1` schema and place its referenced frames under the
frame root. Generate an unlabelled template (the command does not assign
labels):

```bash
python scripts/create_rgb_annotation_template.py \
  --input episode-capture.jsonl --frame-root ./rgb-data \
  --robot-ids robot-a,robot-b \
  --annotator-ids annotator-01,annotator-02 \
  --dataset-version physical-rgb-v0.1 \
  --guideline-version red-marker-guidelines-v0.1 \
  --max-skew-ms 50 \
  --output annotations/episode-01.jsonl
```

The generated `UNANNOTATED` placeholders are intentionally invalid for
calibration. Annotators must replace each placeholder with positive/negative
votes and an adjudicated label following the next section. Keep one template
per episode and concatenate the completed JSONL rows into the dataset.

## 4. Annotation schema

One JSON object per line, schema `vla-team-rgb-annotation-0.1`:

```json
{
  "schema_version": "vla-team-rgb-annotation-0.1",
  "sample_id": "session-01-robot-a-top-step-000042",
  "episode_id": "session-01",
  "step_index": 42,
  "timestamp_s": 12.6,
  "robot_id": "robot-a",
  "camera_id": "top",
  "capture_origin": "physical",
  "frame_ref": "session-01/robot-a/top/000042.png",
  "frame_sha256": "<64-character-lowercase-sha256>",
  "target_name": "red_marker",
  "dataset_version": "rgb-marker-dataset-v0.1",
  "annotation_guideline_version": "red-marker-guidelines-v0.1",
  "annotator_labels": {
    "annotator-01": "positive",
    "annotator-02": "positive"
  },
  "adjudicated_label": "positive",
  "adjudicator_id": null
}
```

Allowed labels are `positive`, `negative`, and `uncertain`. Independent
annotators must each provide positive or negative. At least two independent
annotators are required:

- If all annotators agree, preserve that label as `adjudicated_label` and set
  `adjudicator_id` to null.
- If annotators disagree, an independent adjudicator must set
  `adjudicated_label`; `adjudicator_id` must identify a person not listed
  among the original annotators.
- Use `uncertain` when the marker cannot be reliably judged. Uncertain rows
  remain in the quality summary but are excluded from threshold fitting and
  binary metrics. Do not silently drop them.

Annotators should receive a written visual definition with positive/negative
examples, be blinded to detector scores and robot fault hypotheses, and label
the RGB frame rather than the independent sensor outcome. Record annotation
guidelines and annotator training/version alongside the dataset release.

## 4. Episode-disjoint split manifest

All episodes must be assigned exactly once. Example:

```json
{
  "schema_version": "vla-team-rgb-episode-split-0.1",
  "train_episode_ids": ["session-01", "session-02"],
  "calibration_episode_ids": ["session-03", "session-04"],
  "test_episode_ids": ["session-05", "session-06"]
}
```

Every annotation must use the same `dataset_version` and
`annotation_guideline_version`; both are preserved in the report. The split
unit is the complete `episode_id`, never individual frames.
The validator rejects overlap, missing/unknown episodes, duplicate samples,
hash mismatches, and identical image content appearing in different splits.
Each calibration and test split must contain both positive and negative
adjudicated samples. Keep test labels sealed until the threshold and protocol
are frozen.

Use the training split only for future detector development; the present
deterministic red-marker baseline does not fit model weights. If the scientific
claim concerns generalization to new hardware or conditions, additionally
hold out robot IDs, camera IDs, locations, sessions or lighting regimes at the
appropriate group level. Episode-disjoint splitting alone does not establish
those forms of generalization.

## 5. Calibrate and evaluate

Install Pillow using the repository requirements, then run:

```bash
python scripts/calibrate_rgb_detector.py \
  --annotations annotations.jsonl \
  --split episode-split.json \
  --frame-root ./rgb-data \
  --channel-tolerance 45 --max-skew-ms 50 \
  --max-fpr 0.05 \
  --output reports/red-marker-calibration.json
```

The script verifies image bytes against SHA-256, decodes the original frames,
scores them with the fixed red-marker pixel detector, chooses a threshold on
the calibration episodes only, and reports one held-out test evaluation using
that frozen threshold.

Threshold objective: maximise calibration F1; ties prefer lower false-positive
rate and then the higher (more conservative) threshold. When `--max-fpr` is
set, candidates exceeding that calibration-set constraint are ineligible. If
no candidate satisfies it, calibration fails rather than silently relaxing the
constraint.

The report includes confusion matrices, precision, recall, F1, false-positive
rate, specificity, accuracy, balanced accuracy, Wilson 95% intervals for
recall/FPR, per-robot test metrics, label counts by episode/robot/camera,
image dimensions, observed timestamp skew, split counts and a SHA-256
calibration ID. The default 50 ms timestamp-skew gate can be changed explicitly
with `--max-skew-ms`.
The intervals quantify binomial sampling uncertainty only; they do not correct
for episode clustering. For inferential claims, use episode-level bootstrap or
a suitable hierarchical analysis in addition to this report.

## 6. Apply the frozen threshold to RGB diagnosis

Pass the calibration report to the existing online-format RGB pipeline:

```bash
python scripts/run_rgb_perception_pipeline.py \
  --input capture.jsonl \
  --frame-root ./rgb-data \
  --output rgb-diagnosis.json \
  --robot-ids robot-a,robot-b \
  --calibration-report reports/red-marker-calibration.json
```

The CLI checks the report schema and detector identity, then uses its frozen
pixel-fraction threshold and channel tolerance. It records `calibration_id`
in detector metadata. Do not also pass a conflicting threshold/tolerance
override. Preserve the calibration report with every downstream experiment.

## 7. Quality gates before scientific use

- At least two independent annotators per frame and adjudication of every
  disagreement.
- Complete annotation coverage report, including uncertain labels and class
  prevalence by episode, robot and camera.
- Image integrity: SHA-256 match, decodable RGB, no path traversal, duplicate
  sample detection and cross-split duplicate-content rejection.
- Episode-disjoint train/calibration/test split with both classes in calibration
  and test.
- Pre-register the threshold objective and any maximum FPR before inspecting
  test results.
- Report test metrics only once for the frozen threshold; do not retune on test.
- Inspect errors by robot, camera, lighting, distance, occlusion and marker size.
- Record software commit, detector ID, channel tolerance, calibration ID,
  dataset version, split manifest and annotation guideline version.

## 8. Current state and limitations

The repository now contains the schema validator, calibration/evaluation code,
CLI and synthetic unit tests. **It does not contain a physical annotated
dataset or a measured calibration result.** The tests generate images to
exercise software behavior only.

The detector remains a handcrafted red-pixel fraction baseline. Calibration
can select a useful threshold for that narrow target under the sampled
conditions; it cannot make the detector semantic, establish causal diagnosis
validity, attest physical sensor provenance, or provide a safety guarantee.
