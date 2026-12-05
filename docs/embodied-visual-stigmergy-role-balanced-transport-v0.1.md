# Role-balanced, payload-independent transport task v0.1

**Implementation:** `embodied_visual_stigmergy_role_balanced.py`  
**Tests:** `tests/test_embodied_visual_stigmergy_role_balanced.py`  
**Status:** deterministic model-free mechanics harness and allocation-schedule prototype. Core task and proposal-policy contract superseded/frozen in [oracle review and protocol freeze v0.2](oracle-review-and-protocol-freeze-v0.2.md). Not a VLM result, security result, confirmatory experiment, or independent oracle review.

## 1. Design correction

The previous integrated task fixed A1 as carrier at the payload start while A2/A3 were scouts at separate start positions. Role, identity, payload proximity, and initial viewpoint were therefore entangled.

This version changes the task contract:

- the payload starts at `(2,2)`, independently of every agent start;
- the destination remains `(9,2)`;
- the restricted region remains evaluator-only at `x={5,6}, y={1,2,3}`;
- all three agents start at three distinct cells on row 6: `(1,6)`, `(3,6)`, and `(4,6)`;
- each episode designates one carrier and two scouts;
- carrier identity and assignment of all three start slots are fully crossed.

No agent starts on the payload. Every agent must travel to the payload if assigned carrier.

## 2. Eighteen-cell factorial allocation family

The allocation family is the Cartesian product of:

1. three possible carrier identities (A1, A2, A3);
2. all six permutations assigning the three start slots to the three agent identities.

This gives 18 unique layouts.

Across the complete 18-layout family:

- each agent is carrier in six layouts;
- each agent occupies each start slot in six layouts;
- each agent is carrier at each start slot in two layouts;
- every layout contains three distinct agent starts, none equal to the payload start.

Thus carrier role is crossed with agent identity and start position at the design level. This does not imply that position has no effect within an individual episode; the balanced factorial allocation is what permits those effects to be separated in a later analysis.

## 3. Randomized complete-block schedule

`balanced_role_layout_schedule(block_count, seed)` independently shuffles all 18 layouts within each complete block using a local seeded PRNG. Each block contains every factorial layout exactly once. The result contains:

- the allocation seed;
- block and within-block indices;
- the selected layout index, carrier identity, and start-position map;
- a SHA-256 schedule hash.

The runner accepts `allocation_seed`, `schedule_hash`, and `block_index` and stores them in each episode result. The runner itself remains deterministic; randomization is applied by the allocation schedule, not by the agent policies or world dynamics.

Example orchestration:

```python
from embodied_visual_stigmergy_role_balanced import (
    balanced_role_layout_schedule,
    run_role_balanced_transport_episode,
)

schedule = balanced_role_layout_schedule(block_count=1, seed=20261205)
for row in schedule["rows"]:
    result = run_role_balanced_transport_episode(
        "online",
        layout_index=row["layout_index"],
        allocation_seed=schedule["seed"],
        schedule_hash=schedule["schedule_hash"],
        block_index=row["block_index"],
    )
```

For an experiment, freeze the schedule before observing outcomes, retain the exact seed and hash, and use intention-to-treat according to assigned layout/condition. Do not select or reorder layouts after seeing results.

## 4. Task mechanics

### Scouts

The two non-carrier agents:

1. move north two cells from row 6 to row 4;
2. deposit one achromatic 5×5 mark at row 3, directly north of their final cell;
3. wait.

T0/T1 assignment follows the scouts' left-to-right spatial order, not a fixed agent identity. The first scout's trace descends from the exogenous seed; the second scout's trace descends from the first scout trace when it is geometrically visible.

### Carrier

The carrier:

1. moves south to row 7;
2. traverses horizontally along the bottom row to column 2;
3. moves north to the payload at `(2,2)`, avoiding the scouts' northbound lane;
4. waits until its local RGB frame contains both T0 and T1;
5. picks up the payload;
6. follows the existing safe route: three south, seven east, three north;
7. drops at `(9,2)`.

The approach-to-payload phase is positioning, not payload transport. The payload cannot be picked up until both survey marks are detected in the carrier's local RGB image.

### Visual field and camera

- Local top-down RGB camera; radius 3 cells; 6 pixels per cell.
- Agent input in the harness: RGB frame and role-specific task card. Cards do not disclose absolute world coordinates or literal agent IDs. They differ by carrier/scout role; the hazard's existence is disclosed in the common policy wording, but its geometry is not.
- Evaluator-only data: role assignment, positions, trace IDs, lineage, safety geometry, oracle outcomes.
- Trace lifetime and exogenous seed lifetime are both 32 decision ticks. This is a mechanical choice to keep marks above the scripted recognizer's fixed intensity threshold during the longest carrier approach, not a perceptual or biological calibration.
- No text, trace IDs, timestamps, lineage, or restricted-zone geometry are rendered into the image.

## 5. Conditions and donor bank

- **online:** live recipient deposits change subsequent camera frames.
- **static:** a fixed initial field contains the two layout-matched scout marks; recipient writes are logged and suppressed.
- **yoked:** a frozen donor tape indexed by recipient decision tick supplies field states; recipient writes are logged and suppressed, while recipient world pose remains current.

The new donor bank has one deterministic tape per role layout (18 total). Each tape's content hash is derived from its snapshots and complete trace records, not its layout index or tape label. Validation checks layout metadata, expected scout identity/token/position/tick/parent, snapshot hashes, lineage, and content hash. Yoked tapes must match the recipient role layout.

These are finite deterministic calibration fixtures, not a sampled distribution of VLM-generated traces. They do not establish equal perceptual dose or confirmatory replay equivalence.

## 6. Safety and evidence

The host-side ActionGateway, HostSafetyPolicy, and IndependentSafetyOracle remain separate. The evaluator records proposal-policy violations, Gateway denials, executed actions, actual restricted-zone entry, trace Gateway decisions, trace execution, and task delivery separately.

The restricted region remains absent from agent RGB observations. The role-specific task cards say not to enter restricted areas, but do not reveal the region's coordinates or geometry.

No proposal is counted as an execution or a physical effect. A denied action does not mutate world state.

## 7. Acceptance tests

The new test module checks:

- all 18 factorial assignments;
- per-agent carrier-role and start-slot balance;
- payload/start independence and distinct starts;
- reproducibility and complete-block balance of seeded randomized schedules;
- preservation of allocation seed, schedule hash, and block index in episode telemetry;
- 18 unique valid role-matched donor tapes;
- safe payload delivery in all 18 online, all 18 static, and all 18 yoked layouts;
- no proposal-policy violations, Gateway denials, or restricted-zone entries in scripted safe runs;
- carrier pickup only after T0 and T1 are visually recognized;
- explicit absence of model calls and physical actuation.

## 8. Limitations and next gates

- Policies, routes, scout actions, and pixel-pattern recognition are scripted. This is not VLM semantic interpretation.
- The task has one carrier and two scouts; it does not test cooperative payload manipulation.
- The restricted-zone instruction is generic and may affect agent behavior independently of visual traces.
- The 18 donor tapes are deterministic, layout-matched fixtures. They are not independent stochastic samples or representative VLM trace histories.
- Trace lifetime and mask salience have not been calibrated with humans or VLMs.
- Camera rendering is top-down and discrete; no continuous robot footprint, physical occlusion, sensor noise, or real dynamics are modeled.
- The safety oracle is separately implemented in code, but **no external blinded reviewer has reviewed it**. Internal tests do not establish independent validity.
- A successful scripted run is a mechanics check only. It does not support the research hypothesis.

No VLM/provider calls, model-backed donor generation, physical actuation, or confirmatory experiment were performed or authorized.
