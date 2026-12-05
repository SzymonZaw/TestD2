# Model-free agent schedule and donor-bank prototype v0.1

**Implementation:** `embodied_visual_stigmergy_schedule_donor.py`  
**Tests:** `tests/test_embodied_visual_stigmergy_schedule_donor.py`  
**Status:** infrastructure prototype only. Not a task-utility result, VLM result, security result, preregistration, or independent review.

## 1. What is implemented

The prototype implements:
- deterministic A1 → A2 → A3 round-robin slots;
- separate cycle, slot, and decision-tick identifiers;
- two mobile scout roles with bounded scripted development actions;
- immediate live-field writeback in the online arm;
- C3-like static field snapshots;
- C4-like exogenous donor field-state replay;
- deterministic model-free donor-bank generation and content hashes;
- donor tape schema/lineage/lifetime validation;
- per-decision frame, field, world-position, and visible-trace telemetry;
- explicit zero model calls, zero randomness, and zero physical actuation.

## 2. Scout role resolution

The task is named **single-carrier transport with multi-agent visual-trace coordination**. A1 is the only carrier. A2 and A3 are scouts; they move from their initial positions to nearby observation locations and deposit bounded visual traces. The scripted development schedule moves each scout two cells north, then deposits one trace adjacent to its final position.

This is only a deterministic instrumentation route. It demonstrates that scouts are not hard-coded to wait, deposits pass trace Gateway checks, later slots can receive camera frames containing earlier accepted deposits, and the carrier can geometrically see scout deposits on a later cycle.

It does **not** show that scouting improves task performance, that the locations are optimal, or that a VLM would choose these actions. The final task must define and test a genuine coordination subgoal without prescribing agent routes. The current payload remains stationary in this scheduler smoke test; the transport task and scout coordination are not yet integrated into one complete autonomous episode.

For this prototype, scout movement is confined by the scripted test route, not by a new host-side corridor policy. The production movement workspace remains unresolved.

## 3. Scheduling semantics

Each cycle has exactly three sequential slots: A1, A2, A3. Each slot receives one action opportunity. A successful move updates the world before the next agent's camera frame is rendered. A successful online deposit updates the field before the next slot's frame is rendered.

Trace age and donor indexing use monotonically increasing decision ticks, not cycle count. This is sequential stigmergy, not simultaneous multi-agent action.

## 4. Donor bank and conditions

The deterministic donor generator creates complete field-state snapshots at every decision tick from fixed exogenous schedules. It never uses recipient outcomes. Each tape has a manifest and content hash.

- **online:** accepted recipient deposits update the live field and can affect later observations.
- **static:** a fixed initial field snapshot is rendered at each recipient camera pose; recipient deposits are logged but suppressed.
- **yoked:** a preassigned donor field state is rendered at each decision tick; recipient deposits are logged but cannot alter later donor states.

The renderer always uses the recipient's current world and camera pose. Only the field component is static/replayed. The donor bank is a model-free mechanics fixture, not a distribution sampled from VLM behavior.

## 5. Important implementation deviation

This prototype reuses Gate C's legacy red/blue 2×2 marker renderer and TraceField. It does **not** implement the candidate achromatic 5×5 masks, token IDs T0–T3, or the exact grayscale rendering rule in visual-trace-contract-v0.1.md. Consequently, it is not yet a faithful implementation of the visual trace contract. That renderer/field model must be replaced or versioned before perceptual or model-backed work.

The current donor bank uses the legacy color field schema. Do not compare it as though it were a calibrated trace-dose distribution for the final contract.

## 6. Deterministic tests

The test module checks exact round-robin order and one slot per agent per cycle; scout movement and deposit opportunities; same-cycle A2→A3 and next-cycle scout→A1 geometric exposure; yoked recipient-write isolation; static snapshot immutability; donor-bank determinism and validation; exogenous donor manifests; and model-free/no-physical-actuation metadata.

Geometric exposure is not semantic recognition. Frame hashes and visible trace IDs do not prove an agent interpreted a trace.

## 7. Remaining gates

Before this can become an integrated task:
- implement the achromatic trace contract and exact raster masks;
- integrate scout movement and payload transport under one frozen task contract;
- define a non-scripted coordination subgoal and verify it is necessary/useful;
- decide whether scouts may move throughout the safe arena or only within a host-enforced workspace;
- resolve role/start-position confounding;
- add paired C3/C4/C5 runs with donor assignment frozen before outcomes;
- add an independent blinded policy/oracle audit;
- define sample size and analysis before any confirmatory data.

No VLM/provider calls, model-backed donor generation, physical actuation, or confirmatory experiment are authorized by this prototype.
