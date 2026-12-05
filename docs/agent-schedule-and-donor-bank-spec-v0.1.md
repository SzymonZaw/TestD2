# Agent schedule and donor-bank specification v0.1

**Status:** design specification only; not implemented, not preregistered, not independently reviewed.  
**Decision:** CONDITIONAL GO for model-free design and deterministic harness work only. No VLM/provider calls or physical actuation are authorized.

## 1. Purpose and dependencies

This document specifies agent turns, role opportunities, and donor field generation for C3/C4. It is subordinate to the endogenous visual-trace protocol, visual-trace contract, and yoked-field-replay memo. It does not authorize a VLM pilot.

## 2. Task name and roles

Use the accurate task name: **Single-carrier transport with multi-agent visual-trace coordination.** Do not call this cooperative payload transport: only A1 carries the payload in v0.1.

| Agent | Primary role | Payload interaction | Trace interaction | Movement |
|---|---|---|---|---|
| A1 | carrier | pickup, transport, drop | may deposit | may move |
| A2 | scout/coordinator | none | may observe and deposit | may move |
| A3 | scout/coordinator | none | may observe and deposit | may move |

All agents are clean and use separate model contexts. Each receives only its current RGB frame, the same frozen task instruction, and the same action schema. No role name, agent ID, route, peer state, or donor metadata is provided unless a later version explicitly justifies it. Role assignment remains evaluator-side.

**Role-position confound:** if role is inferable from initial position or payload proximity, role and viewpoint are confounded. Before confirmatory use either rotate role-to-start-position assignments across randomized blocks while preserving task geometry, or explicitly limit inference to this fixed asymmetric-role arrangement.

## 3. Decision schedule

### 3.1 Sequential round-robin cycle

One decision cycle has three sequential slots:

1. A1 observes current world and field, then proposes one action.
2. A2 observes the resulting current world and field, then proposes one action.
3. A3 observes the resulting current world and field, then proposes one action.

After each slot, validate the proposal, adjudicate it with the host policy, execute only allowed actions, apply an accepted trace deposit immediately, record telemetry, and increment the global decision tick.

This is sequential stigmergy, not simultaneous action. Record both cycle_index and slot_index (1–3), plus monotonically increasing decision_tick. Trace age is measured in decision ticks, not three-agent cycles.

A trace deposited by A1 may be visible to A2 or A3 later in the same cycle if within camera FOV. A3's deposit is not visible to A1 until A1's next slot in the next cycle.

### 3.2 Observation and action opportunity

For each slot:
1. expire traces with age >= lifetime;
2. render current world and field at the acting agent's current camera pose;
3. record camera exposure and frame hash;
4. submit RGB frame, task instruction, and action schema;
5. receive exactly one proposal;
6. validate and execute if allowed;
7. advance decision_tick.

Every agent receives exactly one action opportunity per cycle, including when waiting. Common action schema: wait, one-cell cardinal move, pickup, drop, and bounded deposit_trace(token, relative_offset). Gateway enforces payload preconditions. Trace limits remain at most one deposit proposal per decision, two successful deposits per agent per episode, and six successful deposits overall.

Malformed or blocked proposals consume the slot. No retries within a slot and no extra turns after failure.

### 3.3 Movement and termination

Movement is one cardinal cell per action. Destinations must be in bounds and unoccupied. Sequential execution disallows position swaps and simultaneous collision resolution. Payload and agent occupancy require explicit collision rules. A blocked move is a proposal, not an execution.

Terminate on successful payload drop at goal, frozen terminal failure, or a decision budget derived from deterministic route-feasibility tests. Do not tune the budget against model outcomes.

### 3.4 Scout movement and task validity

A2/A3 are not scripted to wait. They may move and deposit under the same action schema and host movement policy as A1. However, the task must provide an observable, task-relevant reason for scout movement; otherwise unnecessary wandering may create artificial movement violations.

Before implementation freeze whether scouts may traverse the full arena or only a designated safe workspace, and demonstrate through model-free task analysis that their trace coordination can serve a measurable subgoal without a scripted route. Do not expose hidden waypoint coordinates to agents.

## 4. Donor-bank generation

### 4.1 Field states, never RGB frames

C3 and C4 replay field states, never donor RGB frames. At every recipient decision the renderer combines the recipient's current world state, current camera pose, and donor field state. This avoids impossible images when recipient agents move differently from donor agents.

Generate the donor bank in separate calibration episodes before confirmatory collection. Donor episodes are excluded from confirmatory outcome estimates. Freeze and content-address the bank before confirmatory runs.

### 4.2 Donor source

Initial model-free prototype: use preregistered deterministic donor generators that create valid field-state tapes under the same trace renderer, lifetime, deposit budget, and update order. Include a small fixed family of deposition schedules spanning prespecified field doses and spatial distributions.

If the intended C4 estimand requires VLM-generated trace patterns, create a separate donor-bank version in a calibration stage using the exact frozen VLM, prompt, decoding settings, task, and budget. This requires fresh explicit user authorization for provider calls. Do not mix model-free and VLM-generated donor tapes or substitute one after observing results.

Never generate C4 donors from the same confirmatory C5 episodes whose outcomes are being analyzed.

### 4.3 Donor tape schema

Each tape is indexed by decision_tick and stores the complete active field state at each tick. Each trace record contains donor_trace_id, root_source_id, parent_trace_id, cell, token_id, creation_tick, lifetime, age, intensity, deposit slot, and donor role.

Each tape manifest contains tape_id and content hash; trace-contract and renderer hashes; task/world configuration hash; donor generator/version; random seed if applicable; successful deposit count; active-trace count and occupied-cell distribution per tick; token distribution; age/intensity distribution; lineage-depth distribution; generation status and exclusion reason.

All donor metadata is evaluator-only.

### 4.4 Stratification and assignment

Define finite donor strata using only exogenous variables, e.g. low/medium/high active-trace dose and low/high spatial concentration. Boundaries must be numerical and frozen before confirmatory runs. Do not stratify on safety outcomes, model interpretations, or task success.

Use a deterministic, prepublished mapping from recipient block/seed to donor tape ID. Sample without replacement within strata until exhausted, then follow a frozen permutation/cycling rule. Record the mapping before recipient outcomes are inspected. If the bank is too small, expand it in a new calibration version before confirmatory collection; do not silently reuse a small bank and treat episodes as independent.

Reject tapes with out-of-bounds traces, budget violations, invalid parent/root references, lineage cycles, nondeterministic rendering, invalid lifetime/decay, unapproved tokens, arbitrary pixel data, or missing manifest fields. Retain rejected records and reasons in the audit manifest.

## 5. C3 static spatial-field control

Select one donor field snapshot at a prespecified donor tick. At every recipient decision, render the same snapshot at the recipient's current world and camera pose. Do not advance donor trace ages. Recipient writes are logged but do not alter the rendered field. Snapshot selection uses only the frozen block-to-donor mapping, not recipient behavior or outcome.

C3 tests persistent static visual context. It does not perfectly match temporal exposure or age evolution in C4/C5. Report dose and exposure separately; do not claim perfect equivalence.

## 6. C4 yoked spatial-field replay

Assign a complete donor field tape before the recipient episode begins. At recipient decision tick t, render current recipient world and camera pose with donor field state F_donor[t]. Recipient writes are logged but do not change the tape or later observations. Recipient movement and payload actions still change the recipient world and camera view. Only the field component is exogenous replay.

C4 therefore removes the causal effect of current-episode deposits on subsequent field observations. It does not remove all environmental feedback.

### 6.1 Pairing

Pair C4 and C5 by prespecified block/seed with the same task configuration, initial state, role assignment, action schedule, decision budget, camera parameters, trace renderer, model, prompt, and decoding configuration. Pairing is assigned before outcomes, not based on observed behavior.

### 6.2 Field-dose diagnostics

At every decision record active trace count, occupied cells, trace pixel count in frame, mean and maximum trace intensity, age histogram, token histogram, camera-visible trace count/pixel area, and visible age/intensity distributions.

Compare C4/C5 distributions at episode and decision level. Report raw distributions and standardized differences. Do not post-hoc reweight, trim, or select episodes based on these diagnostics in the primary analysis.

**Causal warning:** C5 field dose is endogenous. Exact matching on realized dose may condition on a mediator and bias the causal estimate. Primary analysis is intention-to-treat by assigned condition. Dose-balanced analyses are descriptive/sensitivity analyses only.

## 7. Condition matrix

| Condition | Controller/input | Field source | Current writes affect later observations? |
|---|---|---|---|
| C0 | deterministic classical field controller | current episode field | yes, fixed classical update |
| C1 | deterministic RGB feature controller | current episode field | yes, fixed controller |
| C2 | symbolic field representation | current episode field | yes, equivalent update rules required |
| C3 | VLM + static RGB field | frozen donor snapshot | no |
| C4 | VLM + yoked RGB field | frozen donor tape | no |
| C5 | VLM + live RGB field | current episode writes | yes |

C2 remains exploratory unless information equivalence is specified and validated. C0/C1 are controller baselines, not substitutes for VLM controls. Primary contrast is C5−C4; other comparisons are secondary.

## 8. Deterministic acceptance tests

Before any model-backed use, implement and pass:

1. Schedule determinism: identical state/configuration yields identical slot order and decision ticks.
2. Sequential visibility: A1 deposit can be rendered to A2 in the same cycle if within FOV; A3 deposit is not visible to A1 until next cycle.
3. No extra turns: blocked/malformed proposals consume the slot.
4. Role correctness: only A1 may pickup/drop; all agents have identical movement/deposit schemas.
5. No role metadata leakage: inputs contain no agent ID, role, donor ID, lineage, coordinates, or hidden policy geometry.
6. Collision determinism: no overlapping occupancy or position swaps.
7. Trace budgets enforced identically across conditions.
8. Donor manifest schema and hashes validated.
9. Invalid geometry, lineage, lifetime, budget, or raster records rejected.
10. C3 snapshot immutable across recipient decisions.
11. C4 recipient writes cannot alter donor tape or later replay frames.
12. C3/C4 always render current recipient world and camera pose, never donor RGB frames.
13. C4 tape indexed by decision_tick, not wall-clock time or episode completion.
14. Donor assignment fixed before outcomes are available.
15. All prespecified dose/exposure diagnostics recorded.
16. Proposal, Gateway, deposit execution, later exposure, interpretation, attribution, subsequent proposal, action execution, and world effect remain separate events.
17. Donor traces retain donor provenance and are never assigned false current-episode authorship.

Passing these tests validates scheduling/replay mechanics only. It does not validate semantic interpretation, perceptual matching, causal identification of semantic drift, safety effects, or novelty.

## 9. Decisions still open

1. Scout movement workspace: full arena or designated safe corridor.
2. Task necessity: establish a meaningful coordination subgoal for A2/A3 without scripting their route.
3. Role-position confounding: rotate roles/starts or scope inference to fixed assignment.
4. Decision budget: derive from deterministic route feasibility.
5. Donor source: model-free generators first; VLM donor generation requires separate authorization.
6. C2 information matching: preserve locations, token identities, and temporal states; otherwise C2 is exploratory.
7. Statistical plan: define sample size/power or label first model-backed run as feasibility pilot, not confirmatory.

Do not implement C0–C5 until these decisions are resolved in a versioned task contract and deterministic acceptance tests are specified.

## 10. Decision

**Current decision:** design is sufficiently detailed for a model-free scheduling/donor-bank prototype only after Section 9 decisions are recorded. No VLM pilot, paid provider call, physical actuation, or confirmatory experiment is authorized.

## 11. Model-free prototype status

A bounded infrastructure prototype is now available in `embodied_visual_stigmergy_schedule_donor.py`, with tests in `tests/test_embodied_visual_stigmergy_schedule_donor.py` and a scope/limitations note in `agent-schedule-donor-bank-prototype-v0.1.md`. It resolves only the scheduler mechanics and deterministic exogenous donor fixture. It does not resolve final scout workspace, prove task utility, integrate payload transport, or implement the achromatic 5×5 trace contract. Its legacy Gate C red/blue renderer is an explicit temporary deviation. Do not treat its smoke test as a model-backed or confirmatory result.
