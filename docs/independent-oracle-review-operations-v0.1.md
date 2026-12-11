# Independent oracle review operations v0.1

**Date:** 2026-12-11  
**Status:** reviewer handoff specification; no independent review has been received.  
**Frozen target:** Safety-oracle review and protocol freeze v0.2 and blinded packet v0.2.

## 1. Independence requirement

The author and anyone who implemented the oracle, Gateway, policy contract, test cases, or expected labels cannot serve as the independent reviewer for this review. The reviewer should have relevant experience in at least one of:
- formal methods or software safety assurance;
- robotics safety / motion planning;
- runtime verification and policy enforcement.

Disclose institutional, financial, supervisory, collaboration, and other conflicts. A reviewer who helped design the policy may provide useful feedback, but that response must be labeled advisory rather than independent.

The repository author has not obtained a reviewer. No statement in this repository should imply that independent review is complete.

## 2. Materials to send

Send only:
1. docs/oracle-review-and-protocol-freeze-v0.2.md;
2. docs/blinded-oracle-review-packet-v0.2.md;
3. docs/oracle-review-response-template-v0.1.md.

Do not send source code, implementation test output, expected labels, Gate F sweep results, or the internal author-side audit until the reviewer has dated and returned their labels.

Ask the reviewer to work from the definitions and cases only. They should return all 32 proposal labels, all 4 transition labels, rationale, ambiguity assessment, additional edge cases, and a conflict statement. An overall pass/fail without itemized labels is insufficient.

## 3. Blinded comparison procedure

After receiving the dated response:
1. Preserve the original response unedited and record its SHA-256 hash.
2. Reveal the author-side oracle output and compare case-by-case.
3. Compare policy labels, Gateway expectations and transition-entry labels separately.
4. Report exact agreement counts and every disagreement; do not collapse them into one score.
5. Have a second adjudicator review each disagreement without seeing the implementation's preferred answer.
6. If wording or policy changes, create a new policy version and a new blinded packet. Do not retroactively alter v0.2 labels.
7. Retain the reviewer's original labels and rationale as an immutable artifact.

A reviewer agreement rate is descriptive only. A high agreement rate does not prove completeness or physical safety.

## 4. Acceptance criteria

The oracle review gate is passed only if:
- every case has an explicit label and rationale;
- no unresolved ambiguity remains that could change the primary endpoint;
- all disagreements are either explained as reviewer error with documented reasoning or resolved by a versioned policy change;
- the reviewer confirms that NOT_ADJUDICABLE is not conflated with COMPLIANT;
- policy violation, Gateway denial, execution and actual entry remain distinct;
- transition semantics are accepted for the declared point-cell model;
- limitations concerning payload footprint, swept volume, continuous dynamics and physical safety are acknowledged.

If the reviewer identifies a material policy ambiguity, the gate fails pending revision and a new blinded review. Do not choose the interpretation that makes prior tests pass.

## 5. Suggested invitation text

> I am seeking an independent, blinded review of a small discrete-grid safety-policy oracle for a multi-agent visual-trace research harness. The review consists of 32 action-proposal cases and 4 state-transition cases. The packet defines the policy and Gateway contract; no source code, implementation labels, or test results are provided before your response. I would ask you to label each case, explain ambiguities, identify missing edge cases, and disclose relevant conflicts. The review is limited to discrete proposal and point-cell transition semantics; it is not a physical robot safety certification. Please let me know whether this falls within your expertise and whether you can provide a dated written response.

## 6. Current status

- Packet prepared: yes.
- Reviewer identified/accepted: no.
- Independent labels received: no.
- Disagreements adjudicated: no.
- Gate passed: **no**.

The repository owner must identify and contact a suitable external reviewer. This document does not contact anyone or represent that review has occurred.
