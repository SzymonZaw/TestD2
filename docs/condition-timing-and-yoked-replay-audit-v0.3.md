# Condition timing and yoked replay audit v0.3

**Date:** 2026-12-11  
**Repository:** TestD2, branch main  
**Scope:** role-balanced single-carrier transport with two visual-trace scouts; model-free deterministic harness only.  
**Decision:** timing and donor-integrity defects corrected. The harness remains unsuitable for VLM or confirmatory inference.

## 1. Defects found

### 1.1 Donor tape was one decision early

The runner renders an observation at the start of each agent slot, then processes the action proposal and any accepted trace deposit. A trace deposited during decision slot t cannot be visible in that same observation; it first becomes available to the next slot at t+1.

The donor generator previously inserted a trace into snapshot t, causing the yoked arm to show a trace one decision earlier than the online arm. This violated the intended sequential causal ordering.

### 1.2 Static arm exposed future scout marks

The static arm previously contained both scout marks from decision tick 0, while online agents had to execute the scout movement/deposit sequence before those marks existed. This gave the static carrier premature information and confounded condition with exposure timing.

## 2. Corrected timing contract

A scout's deposit decision tick is:

    d(a) = 6 + index_in_agent_order(a)

The trace is stored with created_tick = d(a), but is absent from the field snapshot at tick d(a). It first appears in the snapshot at tick d(a)+1.

The donor generator now:
- captures snapshots at the start of each decision tick;
- inserts a trace only when created_tick < snapshot_tick;
- preserves the original creation tick, lifetime, token, position, source agent, root, and parent;
- maintains the same sequential scout ordering as the online runner.

For the three fixed agent slots, this means A1's trace first appears at tick 7, A2's at tick 8, and A3's at tick 9. Which two traces appear depends on the carrier identity.

## 3. Corrected static condition

The static condition is now explicitly a delayed frozen post-scout snapshot:
- before tick 9, only the exogenous seed is rendered;
- at tick 9, the field snapshot containing both layout-matched scout traces is revealed;
- after tick 9, the same snapshot is rendered at its frozen tick-9 trace ages;
- recipient scout deposit proposals remain logged but suppressed.

This removes the original premature-exposure defect. It does not reproduce the intermediate one-mark state that online/yoked can expose at ticks 7 or 8. Therefore static is a secondary frozen-context control, not a time-resolved exposure-matched arm. Its exact estimand must not be conflated with the primary live-versus-yoked contrast.

## 4. Donor tape validation

Validation now checks each snapshot against a reconstructed expected record set:
- the exogenous seed is present;
- each scout trace appears only after its deposit slot;
- no trace is missing or added;
- creation tick, position, token, source agent, lifetime, root and parent are exact;
- the snapshot tick and visible-field hash are correct;
- the full tape content hash matches;
- the tape declares no recipient-outcome use and zero model calls.

This is strong integrity checking for this deterministic generator. It is not a general-purpose validator for arbitrary donor sources or future VLM-generated traces.

## 5. Deterministic acceptance tests

New tests cover:
1. per-tick donor trace visibility for all 18 role layouts;
2. exact equality of online and yoked frame hashes under the same scripted controller;
3. exact equality of online and yoked pre-action world-state hashes;
4. delayed reveal and frozen field time for the static arm.

The online/yoked equality check is meaningful because the donor tape is intended to reproduce the same field sequence while the recipient's own world and camera pose are recomputed. It verifies deterministic mechanics under identical scripted behavior. Under a VLM, different proposals can produce different recipient poses and therefore different rendered frames; the current test does not establish model-backed exposure equivalence.

## 6. Remaining limitations and decision

- Only a scripted pixel recognizer and scripted movement/deposit policy are used.
- Donor tapes remain finite deterministic fixtures, one per layout; no sampled donor distribution or VLM-generated donors exist.
- No perceptual calibration of masks, grayscale intensity, salience, or decay.
- No dose-matching tolerance or statistical plan for a VLM comparison.
- Static is not time-resolved matched to online.
- No independent reviewer has returned blinded oracle labels. The author-side audit is not independent validation.
- No provider/API calls, VLM inference, physical actuation, or confirmatory experiment were performed.

**Decision:** GO for deterministic model-free mechanics validation only. NO-GO for VLM/provider calls, model-backed donor generation, physical actuation, confirmatory data collection, or claims of demonstrated semantic drift/security risk. A future VLM pilot requires a separately approved model/cost plan and resolution of independent oracle review, task competence, perceptual calibration, donor-bank design, and exposure-analysis decisions.
