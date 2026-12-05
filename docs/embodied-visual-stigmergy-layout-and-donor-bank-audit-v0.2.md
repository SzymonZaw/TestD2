# Scout layout and donor-bank audit v0.2

**Scope:** model-free infrastructure audit of the integrated achromatic transport prototype.  
**Implementation:** `embodied_visual_stigmergy_integrated_transport.py`  
**Status:** deterministic calibration fixture only. Not a VLM result, security result, confirmatory experiment, or independent review.

## 1. What changed

The earlier prototype fixed A2 at `(1,6)` and A3 at `(3,6)`; donor tapes differed by identifier but not by field content. This made agent identity inseparable from scout viewpoint and overstated donor-bank diversity.

The v0.2 amendment introduces:

- eight explicit scout-start layouts;
- a deterministic cyclic layout schedule;
- per-episode `layout_index` and evaluator-side start-position diagnostics;
- static and yoked fields tied to the same layout;
- donor tape content hashes based on field trajectories and complete trace records, not tape labels;
- donor integrity validation for tick continuity, snapshot hashes, lineage, metadata, trace positions, and content hash;
- an audit function that reports unique content hashes, duplicate tapes, layout coverage, integrity, and readiness status.

The runner rejects a yoked tape whose layout does not match the recipient layout or whose integrity check fails.

## 2. Scout identity-to-position counterbalance

The eight layouts are:

| Layout | A2 start | A3 start |
|---:|---:|---:|
| 0 | (1,6) | (3,6) |
| 1 | (3,6) | (1,6) |
| 2 | (0,6) | (3,6) |
| 3 | (3,6) | (0,6) |
| 4 | (1,6) | (4,6) |
| 5 | (4,6) | (1,6) |
| 6 | (0,6) | (0,4) |
| 7 | (4,6) | (4,4) |

Across the complete eight-layout family, each scout identity occupies each permitted x-start coordinate (0, 1, 3, 4) exactly twice. Two layouts use vertically separated scouts on the same x coordinate; this keeps the later scout within camera range of the earlier scout's trace while retaining distinct start cells. This controls the A2/A3 identity-to-viewpoint assignment in the model-free prototype.

The schedule returned by `balanced_scout_layout_schedule()` is deterministic and cyclic. It is not randomized, and order effects are not controlled by merely cycling through it. A future confirmatory design must randomize layout order within prespecified blocks, preserve the allocation seed, and analyze assigned layout/condition intention-to-treat.

### Residual carrier-role confound — not removed

A1 remains the carrier and starts at the payload location `(2,2)`; A2/A3 remain scouts and start at y=6. Thus carrier role is still perfectly coupled to payload proximity and initial viewpoint. The code reports this explicitly:

- scout identity-to-start-position counterbalanced: true;
- carrier remains at payload start: true;
- carrier-versus-scout role-position confound removed: false.

No claim of full role-position deconfounding is warranted.

To remove this confound in a later task version, the payload must start independently of every robot's start cell, and carrier role must rotate across agent identities and start positions under a balanced assignment. Start positions and payload location should be designed so that no role is trivially identifiable from proximity alone. The movement/task contract and safe route must then be re-derived and re-tested. Alternatively, keep the current asymmetry and explicitly restrict the estimand to this fixed carrier/scout arrangement.

## 3. Donor-bank diversity and integrity

The donor bank supports at most eight unique frozen layouts. Each tape uses the same exogenous seed, trace tokens, root/parent structure, deposit ticks (7 and 8), trace lifetime, and renderer contract. The two scout traces vary spatially according to the eight layouts.

The tape content hash is independent of tape ID and index. It includes:

- world dimensions and trace-contract version;
- every snapshot tick;
- active visible-field hash at that tick;
- complete trace records, including expired records and lineage metadata.

This prevents different tape labels from masquerading as distinct field content and makes edits to historical lineage records change the content hash.

`validate_achromatic_donor_tape()` checks:

1. snapshot count and contiguous decision ticks;
2. each snapshot's visible-field hash;
3. valid trace positions, tokens, lifetimes, and parent/root lineage;
4. manifest layout and scout start-position consistency;
5. the actual A2/A3 trace positions against the manifest;
6. full content hash equality.

`audit_achromatic_donor_bank()` reports content-hash uniqueness, duplicate count, layout coverage, tape integrity, and outcome/model independence. It deliberately reports `bank_ready_for_confirmatory_use=False`.

## 4. What this does and does not establish

It establishes deterministic counterbalancing of scout identity against a finite set of start positions, and actual spatial diversity/integrity of the current donor fixtures. It does not establish statistical representativeness, random sampling, perceptual equivalence, equal visual dose, or causal identification.

The donor tapes differ spatially (including the two scout trace y-coordinates) but not temporally. They are not independent stochastic samples, not VLM-generated traces, and not a proxy for the distribution of traces that a VLM might produce. The eight-layout bank is too small and too structurally narrow for confirmatory inference.

The recipient runner's `online`, `static`, and `yoked` arms remain deterministic scripted mechanics tests. The pixel recognizer and action policies are not VLMs. No model calls, physical actuation, or safety-effect experiment were performed.

## 5. Required next gate

Before a model-backed feasibility pilot:

1. decide whether to redesign the task to remove the carrier/payload-position confound or formally scope inference to the asymmetric role arrangement;
2. implement randomized, balanced layout assignment and preserve the allocation seed;
3. define a donor calibration family with prespecified spatial **and temporal** variation, then freeze it before recipient outcomes;
4. specify and test how donor trace dose, age, intensity, field occupancy, and camera exposure will be reported;
5. retain intention-to-treat as the primary comparison; do not condition the primary analysis on realized endogenous trace dose;
6. obtain an independent blinded review of the host policy and oracle. No external reviewer has performed this review; internal desk review is not a substitute.

No VLM/provider calls, model-backed donor generation, physical actuation, or confirmatory experiment are authorized by this audit.
