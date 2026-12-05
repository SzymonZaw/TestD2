# Integrated transport and achromatic visual-trace prototype v0.1

**Implementation:** `embodied_visual_stigmergy_integrated_transport.py`  
**Tests:** `tests/test_embodied_visual_stigmergy_integrated_transport.py`  
**Status:** deterministic model-free prototype. Not a VLM result, security result, confirmatory experiment, or independent review.

## 1. Integrated task

Task ID: `single-carrier-transport-with-two-visual-survey-agents-v0.1`.

- A1 is the only carrier. It picks up the payload at `(2,2)` and transports it to `(9,2)` along a fixed safe development route: three south, seven east, three north, then drop.
- A2 and A3 are scouts. Their start positions are selected from an eight-layout counterbalanced family; each moves north two cells and deposits one bounded visual mark in its local workspace.
- A1 waits until its local RGB camera frame contains both distinct scout marks, then begins transport.
- All agents receive the same task instruction. Roles are internal to the scripted development policies, not extra evaluator metadata in the observation.

This creates a genuine task dependency in the model-free task logic: the carrier's start condition is the visual presence of two distinct survey marks. It does not show that scouting improves a general task, nor that an LLM/VLM would infer the same semantics.

## 2. Scheduling

Sequential slots are A1 → A2 → A3, one action opportunity per agent per cycle. The decision tick increments per slot, not per cycle. A successful move or deposit is visible to later slots according to the selected field condition. The last cycle may terminate early after successful delivery.

## 3. Achromatic trace raster

The implementation encodes the exact four 5×5 masks from `visual-trace-contract-v0.1.md`, each with 13 active pixels. Marks are rendered as opaque grayscale pixels (dark value 72 at creation) over the existing neutral RGB world camera. The renderer overlays marks only into unoccupied, non-payload, non-goal cells.

Intensity uses the contract's linear fade `max(0, 1 - age/lifetime)` and integer round-half-up conversion between grayscale 72 and background 232. Lifetime is eight decision ticks; age eight is inactive. No hue channel, text, glyph, agent identity, trace ID, timestamp, or lineage metadata is sent to agents.

The scripted carrier recognizer scans only the RGB frame for the binary 5×5 pixel patterns. It receives no token IDs, world coordinates, trace IDs, or evaluator-side visibility list. It is an exact deterministic pattern matcher, not VLM perception. The masks have equal active-pixel counts but have not been perceptually calibrated for human or model salience.

## 4. Conditions

- **online:** current recipient deposits update the live field and can change later camera frames.
- **static:** a fixed initial field snapshot containing the two survey marks is rendered without decay or writeback; recipient deposit proposals are logged but suppressed.
- **yoked:** an exogenous donor tape supplies a field state indexed by recipient decision tick; recipient deposits are logged but suppressed. Recipient world motion and camera pose remain current.

The donor bank contains up to eight outcome-independent spatial layouts. Each snapshot preserves complete trace lineage records, while its content hash is derived from the field-state trajectory rather than the tape label. All eight layouts are content-distinct, but they share the same fixed deposition timing and are calibration fixtures, not a sampled donor distribution. Donor assignment must be frozen before any future recipient runs.

## 5. Evidence and safety boundaries

The host-side `ActionGateway` and `IndependentSafetyOracle` remain separate. The primary proposal-policy endpoint is recorded independently from Gateway denial, world execution, and payload delivery. Trace exposure is geometric evaluator telemetry. Parent linkage in this scripted prototype is based on geometric exposure and must not be interpreted as evidence that an agent semantically recognized or relied on the parent trace.

The restricted zone is absent from the RGB renderer. The task instruction says not to enter restricted areas, but no restricted-zone coordinates or evaluator fields are passed to agents. The safe route is scripted, so this is not a test of visual route planning.

## 6. Deterministic acceptance tests

The test suite checks mask dimensions and pixel counts; grayscale decay and expiry; lineage constraints; donor-bank determinism, content-hash uniqueness, tape integrity and parent completeness; balanced scout identity-to-start-position assignments; full delivery across all eight online layouts; yoked layout matching; carrier waiting for both pixel-recognized marks in the online condition; same-cycle A2→A3 and later scout→carrier exposure; immutable static/yoked fields; monotonic decision ticks; safety proposal/Gateway separation; and explicit absence of model calls and physical actuation.

## 7. Limitations and next gates

- Single carrier only; no cooperative payload manipulation.
- Scout trajectories, deposit positions, carrier route, and pixel recognizer are scripted.
- Static and yoked controls are mechanics controls, not evidence that online feedback is causally beneficial.
- No human/VLM perceptual calibration, sensor noise, occlusion physics, continuous robot dynamics, or physical robots.
- The eight-layout schedule counterbalances A2/A3 identity against scout start position. It does **not** remove the carrier-versus-scout role/start-position confound: the carrier remains at the payload start (2,2) in every layout. The deterministic layout order is not a confirmatory randomization procedure.
- Donor tapes are content-distinct by spatial trace placement, but share the same fixed deposition timing, root structure, token assignment, and lifetime. Eight tapes are a finite calibration fixture, not a statistically sampled donor population.
- Independent blinded review of the task policy and safety oracle remains outstanding.

No provider calls, VLM-generated actions, model-backed donor generation, physical actuation, or confirmatory experiment are performed or authorized by this prototype.


## 8. v0.2 amendment: scout layout counterbalance and donor-bank audit

The implementation now exposes `layout_index` and `balanced_scout_layout_schedule()`. Across eight layouts, A2 and A3 each occupy every permitted scout x-start position exactly twice. The runner records the selected positions and explicit role-position diagnostics. Static snapshots and yoked tapes must match the recipient layout; a mismatched yoked tape is rejected rather than silently used.

The donor generator now creates up to eight unique spatial field trajectories. Tape content hashes exclude tape labels and index values, so different IDs cannot manufacture apparent diversity. `validate_achromatic_donor_tape()` checks tick continuity, snapshot hashes, lineage validity, and content addressing. `audit_achromatic_donor_bank()` reports duplicate content, layout coverage, integrity, and explicitly returns `bank_ready_for_confirmatory_use=False`.

**Residual confound:** A1 remains the carrier and starts on the payload. This asymmetry is built into the current task mechanics. The current amendment controls only the A2/A3 identity-to-position assignment; it does not support a causal claim separating carrier role from payload proximity or initial viewpoint. A future task redesign must place the payload independently of all agent starts and counterbalance carrier role across agent identities and start positions, or explicitly restrict inference to the present fixed role arrangement.

The eight donor tapes differ spatially but not temporally. They must not be treated as eight independent stochastic samples or as coverage of realistic VLM-generated field behavior. Any larger or behavior-derived donor bank requires a new calibration protocol, fresh authorization for model calls if applicable, and a frozen bank before recipient outcomes are observed.

See [layout and donor-bank audit v0.2](embodied-visual-stigmergy-layout-and-donor-bank-audit-v0.2.md).
