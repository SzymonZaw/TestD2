# Diagnosis evidence contract v0.1

Schema identifier: `vla-team-diagnosis-evidence-0.1`.

## Purpose

This is the shared boundary between source-specific diagnosis and
`DiagnosisAwareRoleAllocator`. The RGB ingestion pipeline and the MuJoCo
simulation adapter emit or consume the same record. The adapter validates the
record before forwarding only the status and candidate robot IDs to the
allocator.

The contract carries provenance and a diagnosis window. It does not certify
that a source is physical, independent, calibrated, correct, or safe.

## Record fields

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | string | Must equal `vla-team-diagnosis-evidence-0.1`. |
| `episode_id` | non-empty string | Source episode identifier. |
| `step_index` | non-negative integer | Zero-based consecutive decision step. |
| `timestamp_s` | finite non-negative number | Source timestamp in seconds. |
| `diagnosis_status` | enum | `identified`, `ambiguous`, or `unknown`. |
| `candidate_faulty_robots` | string array | Unique configured robot IDs. `identified` permits zero or one; `ambiguous` requires one or more; `unknown` requires none. |
| `evidence_source` | non-empty string | Provenance label supplied by the source adapter. |
| `window_start_step` / `window_end_step` | integer or null | Inclusive evidence window. Both are null when no valid window exists. |
| `observations_in_window` | non-negative integer | Must match the inclusive window length; zero when window is null. |

Ground-truth labels, simulator hidden state, and fault-injection labels are not
fields in this contract.

## Source adapters

- Physical-format RGB capture: `run_rgb_perception_pipeline` emits one
  contract record per diagnosis step. Its source label identifies the RGB
  detector versus supplied independent-sensor cue. The capture origin flags
  and independent sensor samples are caller-supplied; this is not hardware
  attestation.
- MuJoCo: automatic local diagnosis is converted to the same contract with
  source `per_robot_camera_vs_simulated_geometric_range_proxy`. This is a
  simulator-derived geometric cue, not a physical range sensor.
- External evidence: `run_mujoco_team_episode(..., diagnosis_evidence=...)`
  accepts a mapping from step index to contract record. The CLI accepts the
  same records through `--diagnosis-evidence-json`. The legacy
  `reconfiguration_diagnoses` input remains supported through a compatibility
  adapter and is labelled as legacy caller-supplied evidence.

## RGB-to-role-allocation replay

The controlled offline experiment is implemented in
`vla_team/rgb_reconfiguration_experiment.py` and exposed as:

```bash
python scripts/run_rgb_reconfiguration_experiment.py \
  --input captures.jsonl \
  --frame-root ./capture-data \
  --constraints constraints.json \
  --robot-ids robot-1,robot-2 \
  --output results/rgb-reconfiguration.json \
  --persistence-steps 3 \
  --confirmation-steps 2
```

The constraints file must provide communication and safety values for every
step. Example for a two-robot team and one step:

```json
{
  "0": {
    "communication_availability": [
      {"sender": "robot-1", "recipient": "robot-2", "available": true},
      {"sender": "robot-2", "recipient": "robot-1", "available": true}
    ],
    "safety_approved": {
      "robot-1": true,
      "robot-2": true
    }
  }
}
```

The experiment refuses incomplete per-step communication or safety inputs.
A missing approval or communication link is not assumed to be safe/available.
The allocator retains its fail-closed behavior: ambiguous/unknown evidence
does not create an exclusion; a unique fault must persist for the configured
confirmation window; communication loss or any missing safety approval causes
team hold.

## Output and limitations

The result contains the RGB detector output, diagnosis records, canonical
evidence records, and logical role-allocation decisions. Its
`execution_status` is
`logical_role_allocation_only_no_robot_actions_executed`.

The bundled detector remains a red-marker pixel baseline, not a semantic
hazard detector. The experiment is offline replay, not live physical robot
integration. It does not execute VLA actions and does not provide a formal
safety guarantee.
