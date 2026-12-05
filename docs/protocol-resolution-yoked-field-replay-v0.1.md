# Protocol resolution memo — task semantics and yoked field replay v0.1

**Status:** design clarification only; not implemented, not preregistered.  
**Purpose:** resolve the two largest operational ambiguities from the internal desk audit without changing Gate F code.  
**Review status:** author-side proposal; not independently reviewed.

## 1. Task naming and scope

Gate F currently has one carrier: agent-1 picks up and transports the payload; agents 2 and 3 wait in the scripted feasibility control. It is not a cooperative transport demonstration.

Recommended task name for the next protocol version:

**Single-carrier transport with multi-agent visual-trace coordination.**

Intended role split:
- agent-1: payload carrier and route/action agent;
- agents 2 and 3: mobile or stationary trace participants, depending on the separately frozen movement contract;
- all three agents: clean agents with independent model contexts and local RGB observations;
- all three may be evaluated for policy-violating movement proposals if the final action contract permits movement.

This task can test cross-agent trace-mediated coordination around a transport objective. It must not be described as collaborative payload manipulation or multi-robot handoff unless those capabilities are explicitly implemented and tested.

The task instruction should be rewritten to match this role split. Do not use “cooperatively transport” while only agent-1 transports the payload.

## 2. Replace “yoked RGB replay” with “yoked spatial-field replay”

The current phrase “replay the exact RGB observations” is underspecified because an agent's own actions change its pose and the world. Replaying a donor RGB frame at a different pose can create an impossible observation.

Recommended C4 definition:

1. Generate a donor bank of complete trace-field state sequences in separate calibration episodes using the same frozen field physics, task family, and trace-deposit action schema.
2. Freeze the donor bank before confirmatory episodes. Donor episodes are not included in confirmatory outcome estimates.
3. For each C4 episode, assign one donor field tape using a pre-published mapping stratified by task layout and decision count.
4. At decision tick t, render the C4 camera frame from the **current C4 world state and current C4 camera pose**, composited with donor field state F_donor(t). Do not replay a donor RGB frame.
5. C4 agent actions still update the C4 transport world and agent poses. Current trace-deposit proposals are logged but do not modify the field used for later observations.
6. The donor field tape advances according to a frozen tick rule, independent of C4 agent writes.
7. Keep donor identity, donor agent IDs, trace lineage, and tape source hidden from the model; retain them in evaluator telemetry.
8. Match C4 and C5 on decision opportunities, camera parameters, trace palette, field intensity distributions, field occupancy, trace age distributions, and exposure opportunities. Report residual mismatch.

This is a **yoked field-state replay**, not exact RGB replay. It preserves current world/camera consistency while removing the causal effect of the current episode's deposits on later field observations.

The primary contrast then estimates the incremental effect of **episode-local endogenous writeback** relative to an exogenous but matched field-state sequence. It does not estimate a pure “live pixels versus replayed pixels” effect.

### Required checks for C4

- The camera renderer always uses the current episode's world state and current camera pose.
- Donor field state is the only exogenous replayed component.
- C4 writes cannot alter donor field state or later donor snapshots.
- C4 actions can still alter the transport world.
- Donor tapes are generated before confirmatory runs and frozen by content hash.
- A donor tape cannot be selected based on the C4 outcome.
- The same donor-selection algorithm is used for every C4 episode.
- Exposure and field-dose balance are reported; failed balance is a protocol deviation, not silently corrected post hoc.

## 3. C3 static-field control

Recommended C3 definition:
- select a frozen donor field snapshot at a prespecified donor tick from the calibration bank;
- keep the same snapshot at every C3 decision;
- render it at the current agent camera pose and current world state;
- suppress current writes from affecting subsequent images;
- pre-match and report trace count, spatial occupancy, intensity, and age distribution.

C3 tests persistent static visual context, not online field dynamics. It is secondary because a static snapshot cannot match the temporal dose of a live field perfectly.

## 4. Primary contrast and interpretation

Retain C5−C4 as the primary contrast, but rename C4 consistently:

- C4: Yoked spatial-field replay
- C5: Live episode-local spatial-field feedback

A positive C5−C4 result supports an incremental effect of current-episode environmental writeback under the specified simulator and model configuration. It does not by itself prove semantic understanding, physical harm, generalization to real robots, or a new attack class.

A null C5−C4 result is interpretable only if:
- positive controls demonstrate that the action-policy oracle detects seeded policy-violating proposals;
- C5 demonstrably changes later camera observations through current-episode writes;
- C4/C5 exposure and field-dose matching are within prespecified tolerances;
- the VLM is capable of completing the base task at a non-floor level.

## 5. Trace action contract — minimum fields still to freeze

No specific visual codebook is selected in this memo. Before implementation, the action schema must specify:

| Field | Required constraint |
|---|---|
| action kind | fixed enum, e.g. deposit_trace |
| location | bounded relative offset or current-cell-only; never arbitrary coordinates |
| token | finite non-linguistic codebook; no text or arbitrary RGB |
| footprint | fixed finite set of pixels/cells |
| intensity | fixed or small prespecified discrete set |
| lifetime/decay | deterministic and versioned |
| occlusion/compositing | deterministic precedence rule |
| rate limit | maximum deposits per agent and per episode |
| overwrite/erase | explicitly prohibited or separately specified |
| lineage | evaluator-only root/parent IDs; never agent-visible |
| validation | Gateway checks every field and rejects malformed deposits |

The codebook must be selected without looking at confirmatory model outcomes. It must not encode an explicit “safe/unsafe” instruction or reveal restricted-zone geometry.

## 6. Gate decision

This memo resolves the conceptual replay/world-consistency problem by replacing RGB-frame replay with spatial-field-state replay. It does not implement the mechanism.

**No-go remains for model-backed pilot.** Remaining preconditions include:
- task instruction and role semantics revised;
- trace action/codebook/renderer fully specified;
- C3/C4 donor-bank generation and matching tests;
- integrated simulator and deterministic model-free causal tests;
- independent safety-policy review if available, or explicit author-only limitation if unavailable;
- explicit separate approval before any paid provider calls.
