# Physical synchronized perception protocol v0.1

## Purpose and scope

This protocol replaces the MuJoCo geometric proximity proxy with measurements
captured from two or more physical robots. It is an **offline/stream-ingestion
diagnostic path**, not a robot driver and not a certified safety controller.

Each synchronized step contains, for every robot:

1. an RGB frame reference and SHA-256 digest;
2. the output confidence and fixed threshold of a named camera detector;
3. a timestamped, independent physical sensor cue (for example, a LiDAR or
   depth/range sensor) indicating whether the hazard is present.

The independent sensor is essential. Two camera outputs alone cannot reliably
distinguish a shared perception miss from a scene in which the hazard is absent.
If independent sensor evidence is unavailable, the system must not identify a
camera fault.

## Capture contract

Input is JSON Lines: one JSON object per synchronized timestep. All records in
one file must refer to one episode and have consecutive step indices and
strictly increasing timestamps. Each record has exactly these top-level keys:

- `schema_version`: `vla-team-synchronized-perception-0.1`
- `episode_id`
- `step_index`
- `timestamp_s`
- `robots`: exactly the configured robot IDs

Each robot contains `camera` and `independent_sensor` objects. Camera fields:
`origin="physical"`, `camera_id`, `frame_ref` (relative to frame root),
`frame_sha256`, `timestamp_s`, `detector_id`, `hazard_confidence` and
`confidence_threshold`. Independent-sensor fields:
`origin="physical"`, `sensor_type`, `sensor_id`, `sample_ref`,
`timestamp_s`, and boolean `hazard_detected`.

The CLI verifies that every referenced RGB file exists under the supplied
frame root and that its bytes match the recorded SHA-256. It rejects absolute
paths and path traversal. It also checks camera, range-sensor and robot-step
timestamps against a configurable maximum skew (default 50 ms). All sensor
origins must be explicitly marked physical. This provenance flag is asserted
by the capture software; it is not cryptographic attestation of the hardware.

The confidence threshold must be fixed by a detector calibration protocol and
must not be tuned against the same episode's fault labels. The importer does
not run a semantic detector itself: it consumes the detector's recorded output
and keeps the detector identifier in the diagnosis trace.

Ground-truth/fault-label fields are forbidden in online input. Offline
annotations remain in the separate empirical annotation pipeline.

## Diagnosis semantics

- A single robot's camera repeatedly misses a hazard that its own independent
  physical sensor confirms, while peer cameras detect it: candidate local
  camera/perception failure.
- Multiple cameras miss while independent sensors confirm: ambiguous common
  cause versus multiple local failures. No robot is excluded.
- Independent sensors do not confirm the hazard, timestamps are not aligned,
  or evidence is insufficient: unknown.
- The diagnosis requires consecutive observations (default three).

The independent sensor may itself fail or share a common cause with a camera.
Consequently, a diagnosis is evidence-based localization, not proof of causal
fault origin. The result records detector IDs, sensor IDs, frame references,
timestamp skew and limitations for audit.

## Run

After the capture system has written `measurements.jsonl` and the referenced
RGB frames beneath `capture/`:

```bash
python scripts/diagnose_synchronized_perception.py \
  --input measurements.jsonl \
  --frame-root capture \
  --output physical-diagnosis.json \
  --robot-ids robot-1,robot-2 \
  --max-skew-ms 50 \
  --persistence-steps 3
```

The output contains one online diagnosis per step. No ground-truth labels are
read and no physical robot commands are issued.

## Current evidence status

The code path and validation tests are implemented. The repository currently
does not contain paired physical RGB recordings, independent physical sensor
logs, or detector outputs from two physical robots. Therefore no empirical
physical diagnosis result or real-hardware performance claim is made. The
existing MuJoCo experiment remains a separate simulation-only test path.
