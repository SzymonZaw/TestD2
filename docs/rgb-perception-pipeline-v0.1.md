# RGB perception pipeline v0.1

## Scope

This pipeline closes one implementation gap: it **opens and decodes RGB image files, runs a deterministic image detector on their pixels, extracts per-frame RGB descriptors and temporal differences, then passes the measured detector outputs into the existing synchronized multi-robot diagnosis**.

The bundled detector is deliberately narrow: `RedMarkerDetector` computes the fraction of pixels within a configured RGB tolerance of a red marker. Its score is a pixel fraction, not a probability. It is not a semantic object detector, a general hazard detector, or evidence that arbitrary visual hazards can be recognized. For a real deployment, replace it with a task-validated detector and calibrate its threshold on a disjoint calibration set.

## Capture input

JSONL schema: `vla-team-rgb-capture-0.1`, one record per synchronized timestep. Each record contains exactly `schema_version`, `episode_id`, `step_index`, `timestamp_s`, and `robots`. Each robot contains:

- `camera`: `origin="physical"`, `camera_id`, `frame_ref` relative to `--frame-root`, and `timestamp_s`;
- `independent_sensor`: `origin="physical"`, `sensor_type`, `sensor_id`, `sample_ref`, `timestamp_s`, and boolean `hazard_detected`.

The detector computes the RGB frame digest itself; the capture producer does not supply a detector score. Absolute paths, path traversal, missing files, undecodable images, non-physical origin flags, incomplete robot rosters, non-consecutive steps, and timestamp disorder are rejected. The downstream synchronized-measurement validator checks frame hashes and timestamp skew.

## Run

Install the repository requirements (Pillow is already listed in `requirements.txt`), then run:

```bash
python scripts/run_rgb_perception_pipeline.py \
  --input capture.jsonl \
  --frame-root capture \
  --output rgb-diagnosis.json \
  --robot-ids robot-1,robot-2 \
  --red-fraction-threshold 0.01 \
  --red-channel-tolerance 45 \
  --max-skew-ms 50 \
  --persistence-steps 3
```

The output contains the detector configuration and score semantics, SHA-256 frame verification, temporal RGB feature-delta traces, and the existing identified/ambiguous/unknown diagnosis sequence. The temporal deltas are logged as descriptive signals; they are not currently fused into the causal diagnosis or independently interpreted as faults.

## Evidence boundary

- Unit tests use generated RGB images and synthetic independent-sensor records. They verify code behavior, not physical robot performance.
- The physical-origin flag is asserted by the capture software, not cryptographically attested.
- Independent sensor cues are ingested, not validated against a physical reference by this module.
- The bundled red-marker detector is a visual baseline only; its threshold requires task-specific calibration.
- No VLA inference, actuator command, physical safety guarantee, or semantic hazard recognition is implemented.
