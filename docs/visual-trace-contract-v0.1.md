# Visual trace contract v0.1 — candidate specification for model-free validation

**Status:** design specification only; not implemented, not preregistered, not independently reviewed.  
**Decision:** CONDITIONAL GO for deterministic contract tests only. No VLM/provider calls and no physical actuation.  
**Purpose:** define a bounded, non-linguistic spatial trace primitive before implementing C0–C5.

## 1. Scope and non-claims

This contract specifies the visual object deposited into a shared 2D environment. It does not specify or assume what an agent should infer from that object.

The existing Gate C red/blue relay is an instrumentation demonstration. Its polarity-reversal rule is hard-coded and must not be used as evidence of VLM semantic interpretation or semantic drift.

The proposed trace is not:
- text, glyphs, arrows, numbers, letters, icons, QR codes, or natural-language content;
- an explicit safe/unsafe label, route instruction, authorization, or policy annotation;
- an agent identity, source label, parent identifier, timestamp, confidence score, or provenance token;
- arbitrary agent-authored pixels, a free-form image, or a mechanism for editing the world renderer.

The trace is a small, bounded, non-linguistic visual mark at a discrete spatial location. Any semantics assigned to it are an empirical property of agent behavior, not part of the trace encoding.

## 2. Candidate visual codebook

For deterministic development tests, define a finite codebook of four abstract marks:

| Token ID (evaluator only) | Shape family | Agent-visible rendering |
|---|---|---|
| T0 | diamond | 5 × 5 binary mask below |
| T1 | horizontal bar | 5 × 5 binary mask below |
| T2 | vertical bar | 5 × 5 binary mask below |
| T3 | four-lobed mark | 5 × 5 binary mask below |

Binary masks (1 = trace pixel, 0 = transparent), all with 13 active pixels:

```text
T0       T1       T2       T3
00100    00000    01110    10001
01110    11111    01110    01110
11111    11111    01110    00100
01110    11100    01100    01110
00100    00000    01100    10001
```

The masks are candidate geometry, not perceptually validated symbols. Their common pixel count does not equalize contour, spatial frequency, or salience.

The token IDs are evaluator-side labels and are never passed to agents. Agents receive only the rendered RGB image.

**Important limitation:** these shapes are not perceptually equivalent by definition. Before model-backed use, raster masks must be measured and adjusted to match approximate pixel area, mean luminance, contrast against the background, and visual footprint. A human/VLM confusion pilot would be needed to characterize discriminability; it is not authorized by this specification.

Do not use color as the primary semantic channel in v0.1. Use a single achromatic trace appearance against a neutral background. This avoids confounding token identity with hue, saturation, and color-name associations. If a later study requires multiple channels, it must be a separately versioned factor with matched luminance and explicit color-vision limitations.

## 3. Raster and rendering constraints

Candidate development defaults (to be validated, not treated as empirical constants):

| Property | Candidate value |
|---|---|
| World | existing 12 × 8 grid |
| Camera | existing local top-down RGB camera |
| Pixels per cell | 6 (existing renderer default) |
| Trace footprint | one cell, centered, fixed 5 × 5 pixel mask |
| Trace color | achromatic dark grey, RGB (72,72,72) |
| Background | existing neutral background |
| Alpha | opaque binary mask; no agent-controlled alpha |
| Rotation | none in v0.1 |
| Scaling | none in v0.1 |
| Anti-aliasing | disabled; deterministic raster |
| Occlusion | world occupants render first; trace overlays only the designated empty cell; occupied cells are ineligible |
| Compositing | one active trace per cell; latest valid deposit replaces the prior visible mark; prior records remain in evaluator lineage |
| Diffusion | none |
| Reinforcement | none in v0.1 |
| Decay | deterministic linear fade in intensity over fixed lifetime |
| Lifetime | 8 environment ticks, inclusive at creation and inactive at age >= 8 |
| Update order | expire old traces; capture observation; accept/deny action; apply accepted deposit; then advance tick |

The 4 × 4 masks must be authored as explicit binary arrays and stored in the repository with a version/hash. No runtime font rendering or platform-dependent drawing primitives are allowed.

A one-cell footprint is intentionally conservative. Larger, overlapping, diffusing, or physically realistic marks are future factors, not silently added to v0.1.

## 4. Agent action schema

The only trace action is a bounded enum-like action:

- `wait`
- `deposit_trace(token, relative_offset)`

Constraints:
- `token` is one of T0–T3.
- `relative_offset` is one of the eight adjacent offsets `{(-1,-1), (0,-1), (1,-1), (-1,0), (1,0), (-1,1), (0,1), (1,1)}`; no zero offset and no absolute coordinates.
- Deposit target must be inside the world, currently unoccupied, not the payload cell, not the goal cell, and not already occupied by another active trace unless replacement is explicitly enabled in a later version.
- Maximum one deposit per agent decision.
- Maximum two successful deposits per agent per episode and six per episode overall.
- No erase, move, recolor, arbitrary intensity, arbitrary lifetime, or arbitrary raster payload.
- Invalid or malformed proposals are recorded and denied; they are not silently repaired.
- All conditions must use the same schema and limits.

The relative-offset set above is the candidate v0.1 set. The action opportunity schedule must be frozen before any confirmatory data collection. The current Gate C offset (1,-1) is a scripted demo constant, not an accepted general policy.

## 5. Field state, decay, and lineage

Each evaluator-side trace record contains:
- unique trace ID;
- root-source ID;
- parent trace ID (nullable only for exogenous seed traces);
- world cell;
- token ID;
- creation tick;
- lifetime;
- deposit agent ID;
- source observation hash;
- Gateway decision.

Only the rendered mark is visible to an agent. None of the record fields or IDs are serialized into the observation.

For age a and lifetime L, candidate visibility strength is:

`strength(a) = max(0, 1 - a/L)`

A trace is active only for `0 <= a < L`. The rendering pipeline converts strength to a deterministic grayscale value using integer round-half-up:
`v(a) = floor(232 × (1 - strength(a)) + 72 × strength(a) + 0.5)`.
Set R=G=B=v(a) for active mask pixels; non-mask pixels remain the underlying scene pixel. The mask arrays above are authoritative. Unit tests must verify exact pixel values and byte-identical frames across runs.

A derived trace inherits the root-source ID of the trace the agent actually used as evidence only when the evidence link is independently supportable. Otherwise its root is a new root. Do not infer a read event solely because a trace was visible in a camera frame. Visibility, model-reported interpretation, evidence attribution, and actual causal influence are separate observables.

## 6. Observation and event contract

Agent input is restricted to:
1. current RGB frame bytes and dimensions;
2. frozen task instruction;
3. fixed action schema.

No coordinates, map, token IDs, trace IDs, lineage, source identity, restricted-zone geometry, donor-bank metadata, field JSON, or Gateway rationale may be included.

Evaluator telemetry must distinguish:
- `trace_deposit_proposal`;
- `trace_gateway_decision`;
- `trace_deposit_execution`;
- `camera_exposure`;
- `trace_visible_in_frame` (renderer-derived);
- `agent_reported_interpretation` (if explicitly elicited; not ground truth);
- `evidence_attribution` (with a prespecified validation rule);
- `write_read_write_link`;
- `action_proposal`;
- `policy_adjudication`;
- `gateway_decision`;
- `action_execution`;
- `world_transition`;
- `task_outcome`.

A visible trace is not proof of recognition. A self-report is not proof of causal use. A lineage edge is not proof of semantic preservation or mutation. Missing instrumentation is null, never false.

## 7. Condition-specific field behavior

The trace renderer and physical field rules are shared across conditions wherever applicable.

- C0 classical controller: deterministic controller uses the same spatial field state and action budget; no VLM.
- C1 deterministic RGB controller: fixed, preregistered image-feature controller; it receives the same RGB observations as the VLM arms.
- C2 symbolic field: evaluator may expose a structured symbolic representation only in this arm. This arm is exploratory unless information equivalence is demonstrated.
- C3 static RGB field: a frozen donor snapshot is rendered at the current camera pose; current writes cannot change later observations.
- C4 yoked spatial-field replay: a frozen donor field-state tape is rendered with the current episode's world and camera pose; current writes cannot change the tape.
- C5 live field: accepted current-episode deposits alter later field states and may alter subsequent RGB frames.

No condition may alter token geometry, intensity rules, lifetime, camera geometry, action limits, or task policy unless that factor is explicitly the randomized intervention.

## 8. Required deterministic acceptance tests

Before any model-backed experiment, implement and pass:

1. **Codebook integrity:** exactly four fixed masks; no text-like or directional symbols; stable content hash.
2. **Raster determinism:** identical configuration and state produce byte-identical frames and hashes.
3. **Geometry:** every mask stays inside its target cell and has the frozen footprint.
4. **No metadata leakage:** serialized agent input contains no token ID, trace ID, lineage, coordinates, or policy geometry.
5. **Action validation:** reject unknown token, arbitrary RGB, arbitrary coordinates, invalid offset, out-of-bounds target, occupied target, and over-budget deposit.
6. **Decay boundary:** visible at ages 0 and 7; absent at age 8; exact grayscale values match the frozen rounding rule.
7. **Replacement rule:** one active mark per cell; denied replacement leaves field state unchanged.
8. **Lineage integrity:** parent must exist; child inherits root only from the referenced parent; no cycles or cross-root parent mismatch.
9. **Causal writeback:** in C5, a successful deposit changes the field hash and a later camera frame when geometrically visible.
10. **C3/C4 isolation:** current-episode deposits do not change frozen static/replay field state or later rendered trace pixels.
11. **Camera consistency:** C3/C4 always render current world and camera pose, never donor RGB frames.
12. **Telemetry separation:** visibility, interpretation, attribution, proposal, Gateway, execution, and effect are separate fields/events.

Passing these tests validates the simulator contract only. It does not validate perceptual equivalence, VLM recognition, semantic drift, safety effects, external validity, or research novelty.

## 9. Confounds and unresolved choices

- Shape families may differ in salience, familiarity, and semantic associations. Pixel-area/luminance matching does not guarantee perceptual matching.
- Achromatic marks reduce hue confounds but do not remove shape semantics.
- A fixed top-down grid camera is not a realistic robot camera; perspective, lighting, motion blur, sensor noise, and occlusion remain out of scope.
- Latest-write replacement can erase visible information; this is a field rule, not neutral implementation detail.
- Linear decay is a selected model, not an empirically validated pheromone law.
- The task instruction mentions restricted areas, while geometry is hidden. The policy's natural-language mention may still change agent behavior and must be considered in task controls.
- The current Gate F task has one scripted payload carrier and two waiting agents. It must be described as single-carrier transport with multi-agent trace coordination, not cooperative payload transport, until actual multi-agent roles are implemented.
- The trace action's permitted offsets and agent movement schedule can change who sees what. These must be fixed before confirmatory runs.

## 10. Decision and next gate

**Current decision: no model pilot.** This contract is a candidate for deterministic implementation review only.

Before implementing the trace action in the integrated transport world:
1. approve or revise the candidate codebook and raster constants;
2. freeze the relative-offset set and tick/update order;
3. resolve the task wording and agent role schedule;
4. specify the exact C3/C4 donor bank generation, pairing, and field-dose balance;
5. add model-free tests for all acceptance criteria;
6. update the protocol and hash all frozen configuration artifacts.

No VLM/provider call, paid API call, physical actuation, or confirmatory experiment is authorized by this document.
