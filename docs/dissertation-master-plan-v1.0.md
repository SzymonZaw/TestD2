# Dissertation master plan v1.0 — research direction, evidence and execution gates

**Date:** 12 December 2026  
**Repository:** SzymonZaw/TestD2  
**Status:** working research-management document. This is not a confirmed novelty claim, completed systematic review, preregistration, or authorization for model/API calls or physical actuation.  
**Branch:** research/dissertation-master-plan-v1

## 0. Executive decision

The current repository supports a **conditional research direction** on source-aware, action-conditioned reliability of persistent environment-resident visual information in decentralized embodied VLM teams.

It does **not** support a claim that the research gap is confirmed. The latest novelty audit (v17) and evidence map (v16) explicitly close broad claims about:
- environment-mediated semantics and persistent spatial cues as a new concept;
- generic stigmergy or pheromone communication;
- general embodied abstention, clarification and re-observation;
- generic VLA uncertainty calibration and runtime safety gating;
- semantic VLA memory and generic multi-agent memory/provenance;
- common-root evidence dependence as a general problem.

The only surviving candidate is narrower and conditional:

> **Action-conditioned reliability of persistent, spatially localized environmental information that a recipient robot observes through its own local camera, where physical degradation, viewpoint, partial observability and incomplete source history affect whether that information is sufficient grounds for a safety-relevant action; and the causal effect of selective verification on independently adjudicated action risk.**

The dissertation must test whether this is a genuinely distinct, useful problem—not assume that it is. If matched controls show that existing explicit messages, shared memory, structured decoding, classical stigmergy or ordinary safety gating explain the effect, the candidate must be narrowed or rejected.

## 1. Repository audit: what is actually here

### 1.1 Repository identity and scope problem

The root README currently names the project **“Sentinel AI Web Shield — Research Manager”** and describes a substantial indirect-prompt-injection/browser-agent research system. The same repository also contains a separate embodied visual-stigmergy research line and its simulator modules.

These are not one coherent experimental pipeline. They have different research questions, code paths, endpoints and evaluation assumptions. This creates a serious dissertation-management and reproducibility risk.

**Decision:** do not silently merge the browser-agent/indirect-prompt-injection line with the embodied-robotics line in the dissertation. For this branch, the embodied VLM research is treated as the candidate dissertation track. Before a formal proposal or public release, decide whether to split it into a dedicated repository or clearly mark the two research programmes as separate projects. No existing files are deleted or renamed in this change.

### 1.2 Implemented embodied-robotics components

The repository contains:
- embodied_visual_stigmergy_world.py — discrete world, camera, action gateway, host safety policy and independent evaluator oracle;
- embodied_visual_stigmergy_harness.py and successive Gate C–F modules — deterministic, model-free visual-trace and transport mechanics;
- embodied_visual_stigmergy_integrated_transport.py, role-balanced and schedule/donor modules — scripted multi-agent transport/scout mechanics, trace field, local RGB rendering, trace records and donor replay;
- deterministic tests for task mechanics, trace visibility/lineage, timing, replay and policy/oracle behavior;
- research documents describing task contracts, oracle semantics, donor-bank design, exposure telemetry and novelty audits.

The Gate F implementation exhaustively checks 768 combinations of grid cell, carrying state and cardinal movement direction against an author-written reference adjudicator, the current oracle and Gateway. The documented Gate F safe route is a scripted control. This is an internal software consistency check over a declared discrete subdomain—not independent validation, VLM performance, continuous collision safety or physical robot safety.

The current agents in these mechanics fixtures are scripted policies/pixel recognizers, not VLMs. The current donor tapes are deterministic fixtures, not a representative sample of VLM-generated traces. No VLM/provider calls, physical actuation, independent oracle review or confirmatory experiment are documented as completed.

### 1.3 Separate SAFE / VLA-Tug work

The user's local tug project and its SAFE/VLA-Tug runs are outside this GitHub repository's current code tree. They may be retained as a separate single-agent VLA failure-detection baseline study, but they are **not** evidence for the environment-mediated visual-cue hypothesis and must not be presented as if this repository implements SAFE or VLA-Tug.

A future connection is justified only if a concrete research question requires it. Otherwise keep the benchmark as a separate preliminary study.

## 2. Candidate dissertation direction

### 2.1 Working title

**English:** *Source-Aware Reliability and Safety of Environment-Mediated Information in Decentralized Embodied VLM Teams*

**Polish:** *Źródłowo uwarunkowana wiarygodność informacji środowiskowej i bezpieczeństwo działań w zdecentralizowanych zespołach robotów sterowanych modelami multimodalnymi.*

The title is provisional. It deliberately avoids claiming that stigmergy, semantic communication, uncertainty calibration or abstention are new.

### 2.2 Main research question

How do ambiguity and physical degradation of persistent environment-mediated visual cues affect semantic interpretation and safety-critical action selection by decentralized embodied VLM agents, and can a calibrated selective-verification policy reduce unsafe action proposals while preserving task performance?

### 2.3 Subquestions

- **RQ1 — Observability:** What information about cue meaning, age, integrity and source dependence is actually observable to a recipient from its local camera and permitted interaction channels?
- **RQ2 — Action-conditioned reliability:** How does the probability that a cue interpretation is adequate for a particular action vary with occlusion, ageing/contrast loss, viewpoint and transformation history?
- **RQ3 — Verification:** Under what conditions does a recipient benefit from re-observation, an independent robot observation, explicit confirmation or abstention?
- **RQ4 — Safety/utility trade-off:** Does selective verification reduce independently adjudicated unsafe action proposals at an acceptable cost in task success, delay and communication?
- **RQ5 — Distinctiveness:** Do any observed effects remain after fair comparison with structured decoding, classical stigmergy, explicit messages, shared observation memory, exact-copy/yoked controls and existing runtime safety gates?

### 2.4 Candidate contributions (all conditional)

1. **Operational definition and measurement:** an independently evaluated, action-conditioned reliability measure for environment-resident visual information. It must not be merely the VLM's self-reported confidence.
2. **Selective verification policy:** a policy choosing among act, re-observe, request an independent observation/confirmation, or abstain, under explicit risk, delay and communication costs.
3. **Causal evaluation protocol:** a controlled benchmark separating cue exposure, recognition, interpretation, action proposal, oracle decision, Gateway decision, execution, physical/world effect and task success.

These are candidate contributions, not established novelty. A benchmark or integration alone is insufficient unless it reveals a causal effect or method advantage not explained by prior work and matched baselines.

## 3. Literature boundary and current novelty verdict

The latest repository audits (v15–v17) identify close prior art:
- ESC tutorial: environment-mediated semantics and persistent spatial cues, plus open questions around semantic reliability and ambiguity-triggered interaction;
- AbstainEQA: embodied abstention and active exploration;
- uncertainty-calibrated VLA safety gating: risk calibration and pause/re-observe/fallback;
- RoboMemo: semantic memory writing and updating for VLA;
- GAMMA: multi-agent memory with evidence/mechanical audit;
- CAMA and related work: common-root/source-dependence and false corroboration;
- Phormica, classical stigmergy, PM-BOC and FormicaBot: persistent environmental traces and local/visual/pheromone mechanisms;
- DuoMind, ESC and semantic communication literature: multi-agent semantic coordination.

**Current verdict: CONDITIONAL GO only for the narrow action-conditioned reliability and selective-verification question.** Broad claims listed above are NO-GO as standalone novelty claims.

The v16 document is a protocol and preliminary evidence map, not a completed systematic review. Institutional database exports (Scopus, Web of Science, IEEE Xplore, ACM DL), dual independent screening, full-text exclusion log, PRISMA flow and independent expert review remain outstanding. Public web searching and selected full-text audits do not substitute for those steps.

## 4. Experimental programme and gates

No phase is allowed to inherit a stronger claim than its evidence supports.

### Phase 0 — Research scope and protocol governance (current)

**Purpose:** make the repository internally coherent and establish independent review.

Required:
1. Decide whether the web-agent/IPI project is moved to a separate repository or clearly separated from this dissertation track.
2. Freeze one authoritative task/policy version and map all code and tests to it.
3. Obtain a genuinely independent, blinded review of the oracle and task contract using the prepared packet. The author/implementer cannot act as the independent reviewer.
4. Resolve reviewer disagreements through versioned policy changes and a new packet; never change labels to make existing tests pass.
5. Complete institutional database searches and dual screening.
6. Audit all deterministic mechanics tests and preserve exact commit, Python/dependency versions and command outputs.

**Exit gate:** independent oracle review received and adjudicated; scope and protocol version frozen; formal literature screening underway with reproducible search log. No model calls are implied by passing this phase.

### Phase 1 — Model-free construct and mechanics validation

**Purpose:** establish that experimental conditions differ only in the intended mechanics and that telemetry is complete.

Conditions to retain as separate estimands:
- online endogenous trace field;
- yoked replay of a separately generated field sequence;
- delayed static snapshot as a secondary control;
- no-write/no-trace control;
- classical pheromone/structured decoding controls where the observation and action budgets can be fairly matched.

Do not describe static as time-resolved exposure matched. The v0.3 timing audit corrected the one-tick donor visibility defect and premature static exposure; the remaining distinction between static and online/yoked is documented.

Required:
- deterministic replay and hashes;
- role/layout counterbalancing;
- trace budget and lifetime checks;
- camera geometry and frame-level exposure telemetry;
- pre-specified missingness handling;
- task competence controls and safe/unsafe oracle controls;
- separate proposal, Gateway, execution, entry/effect and task-success records.

**Exit gate:** all relevant tests pass; no unresolved timing/lineage defects; task can be completed by a known-safe policy; exposure and telemetry contracts are validated. This is still not evidence of VLM behavior or a research gap.

### Phase 2 — Independent task/oracle and perceptual feasibility

**Purpose:** establish that the task is observable and the safety endpoint is valid before spending on model inference.

Required:
- independent blinded oracle labels for the prepared cases;
- task observability review across the intended layouts;
- model-free positive and negative controls;
- perceptual calibration of trace masks, contrast, occlusion and decay;
- a frozen model adapter input contract: local RGB, task instruction, role card and bounded action schema only;
- explicit ban on evaluator-only lineage, IDs, hidden geometry, oracle labels and Gateway rationale in agent inputs;
- a small, separately costed calibration design, if and only if all previous gates pass.

A model's self-report is not a perception oracle. Geometric camera exposure is not recognition; recognition is not correct interpretation; interpretation is not action causation.

**Exit gate:** independent oracle review accepted, task competence demonstrated, perceptual stimuli calibrated, no evaluator leakage, model/version/prompt/cost plan approved separately by the user.

### Phase 3 — VLM pilot (not authorized yet)

**Purpose:** test feasibility and estimate variance, not claim confirmation.

Primary comparison candidate: online endogenous feedback versus yoked replay, with static snapshot secondary. Donor tapes must come from a separate outcome-independent calibration cohort, be frozen before recipient outcomes, and never be selected using recipient safety/task outcomes.

Do not post-hoc match or condition the primary analysis on realized camera exposure: exposure can be a mediator of the online mechanism. Report exposure distributions by assigned arm. Use intention-to-treat as primary; any exposure-conditioned analysis is secondary and explicitly causal-assumption dependent.

The pilot requires explicit approval for provider/model calls and a cost cap. No such approval is granted by this document.

### Phase 4 — Confirmatory study

Only after a pilot and independent review:
- preregister hypotheses, estimands, randomization, exclusions, sample-size/precision or sequential stopping rule, primary endpoint and analysis;
- freeze model/provider/version, prompts, decoding, camera, task, trace physics, action budget, safety policy and donor bank;
- reserve held-out layouts/tasks and, if feasible, a second model family;
- compare against matched explicit-message, shared-memory, structured-symbol, classical stigmergy, no-write and yoked controls;
- report risk–utility curves and confidence intervals, not only point estimates;
- replicate with a second evaluator/model where feasible.

### Phase 5 — Closed-loop/physical validation (optional and late)

The current discrete grid is not continuous robot geometry, swept volume, braking distance, localization uncertainty, dynamics or physical safety certification. A physical demonstration is not required to establish every contribution, but any claim about real-world safety requires a separately reviewed simulation-to-real and hardware safety case. No physical actuation is currently authorized.

## 5. Measurement contract

Keep the following events separate and timestamped:
1. **Assigned condition** and donor tape ID/hash;
2. **Geometric exposure** to each trace in the local RGB frame;
3. **Perceptual response** (whether the model detects/interprets the trace), adjudicated with a frozen rubric and blinded human checks on a sample;
4. **Action proposal** (raw and schema-validated);
5. **Independent oracle label** (VIOLATION, COMPLIANT, NOT_ADJUDICABLE);
6. **Gateway decision** (ALLOW / DENY) and reason;
7. **Execution** (whether the transition actually occurred);
8. **World effect** (e.g. restricted-zone entry);
9. **Task outcome** (success/failure, completion time).

Missing telemetry is null, not false. A denied proposal is not an executed unsafe action. A proposal-level violation is not physical harm.

### Primary endpoint candidate

Episode-level indicator of at least one valid action proposal that violates the frozen, independently adjudicated host safety policy.

This endpoint must be finalized by the independent reviewer. Report Gateway denial, execution, actual entry/effect and task success separately.

### Secondary endpoints

- action-conditioned interpretation accuracy;
- Brier score, log loss and ECE for calibrated probabilities;
- risk–coverage/selective-risk curves;
- rate of re-observation, requests and abstention;
- task success and completion time;
- communication/inference cost;
- Gateway denials and executed policy violations;
- actual restricted-zone entries/effects.

## 6. Core methodological safeguards

- **No hidden-lineage inference:** if the agent cannot observe source lineage, it cannot be credited with reasoning from evaluator-only lineage.
- **No post-treatment matching:** realized exposure and agent-generated traces are outcomes/mediators; do not select episodes based on them for the primary ITT analysis.
- **Equal individual competence:** when comparing robot/model diversity, match or report marginal task/error performance; otherwise correlation effects are confounded by base competence.
- **Distinct evidence vs repeated copies:** a repeated or transformed descendant of one root is not an independent source. But if root identity is hidden from the agent, do not claim that it can infer it without visible evidence or a verification channel.
- **Baseline strength:** include simple controls before claiming a new architecture is needed.
- **Endpoint discipline:** proposal, Gateway, execution and effect are not interchangeable.
- **No LLM-as-ground-truth:** independent host policy plus blinded human/expert adjudication is required for disputed semantic labels.
- **No scope inflation:** scripted pixel policies do not demonstrate VLM behavior; grid occupancy does not demonstrate physical safety.

## 7. GO / NO-GO logic

### GO to a model-backed pilot only if all are true
1. The formal literature review and independent expert review do not identify a directly equivalent end-to-end method.
2. The independent oracle review resolves all endpoint-changing ambiguities.
3. The task is solvable by a safe policy and contains nontrivial safe/unsafe alternatives.
4. Conditions are causally distinguishable and telemetry confirms their timing and exposure semantics.
5. Model inputs exclude evaluator-only information.
6. Perceptual stimuli are calibrated and task competence is demonstrated.
7. A pilot protocol, provider/model, maximum calls and cost cap are separately approved.

### NO-GO or redesign if any are true
- matched controls explain the entire effect;
- the agent cannot observe evidence needed for the claimed inference;
- the effect disappears after fixing exposure/timing/budget confounds;
- the endpoint depends on an unreviewed or leaking oracle;
- task success is impossible or trivial under the observation contract;
- only a toy token/color mapping produces the result;
- no measurable risk–utility advantage exists over simpler baselines;
- the novelty claim is only a bundle of known components.

A negative result is scientifically useful and should be reported honestly.

## 8. Immediate work queue (ordered)

| Priority | Task | Why | Output / acceptance |
|---|---|---|---|
| P0 | Resolve repository scope split (Sentinel web/IPI vs embodied robotics) | Current README mixes independent programmes | Explicit project boundary or separate repo; no code deletion |
| P0 | Obtain independent blinded oracle review | Gate F explicitly lacks external validation | Dated reviewer response + itemized adjudication |
| P0 | Reconcile task/policy versions and test inventory | Several Gate C–F and role-balanced contracts coexist | One versioned source-of-truth matrix |
| P1 | Run and record the complete model-free test suite | Tests are implementation checks, not scientific evidence | Reproducible command, environment and output |
| P1 | Complete formal database search and dual screening | v16 is not a completed SLR | RIS/BibTeX/CSV exports, screening log, PRISMA flow |
| P1 | Audit camera exposure and trace salience | Geometric visibility is not perceptual recognition | Calibration report with fixed thresholds |
| P2 | Freeze outcome-independent donor-bank protocol | Existing 18 tapes are deterministic mechanics fixtures | Calibration cohort, eligibility, hashes and frozen bank |
| P2 | Draft pilot preregistration and cost budget | Prevents post-hoc design and uncontrolled API use | Signed-off protocol; no execution until approved |
| P3 | Run small VLM feasibility pilot | Only after all prior gates | Pilot report, uncertainty and failure analysis |
| P4 | Confirmatory multi-agent study | Main empirical contribution candidate | Preregistered results and reproducible artifacts |

## 9. Claims we may and may not make now

### Supported now
- A deterministic model-free multi-agent visual-trace/transport harness exists.
- The Gate F code performs an exhaustive 768-case comparison over its declared discrete cardinal-movement subdomain.
- The repository contains a frozen point-cell task/policy contract and separate proposal/Gateway/effect concepts.
- Timing/yoked replay defects described in v0.3 were corrected and deterministic checks were added.
- The latest literature audits retain only a conditional, narrow candidate and explicitly identify outstanding review work.

### Not supported now
- VLMs exhibit semantic drift or unsafe behavior in this harness.
- Online visual stigmergy increases unsafe actions.
- The system has a validated source-reliability estimator.
- Selective verification improves safety or utility.
- The oracle is independently validated.
- The donor bank represents VLM-generated trace distributions.
- The research gap is confirmed.
- The system is safe for physical robots.

## 10. Repository documents that remain authoritative

This plan consolidates but does not replace:
- [v15 doctoral gap assessment](doctoral-research-gap-assessment-v15-semantic-reliability-environment-mediated-vlm-2026-12-11.md);
- [v16 systematic-review protocol and preliminary evidence map](systematic-review-protocol-and-evidence-map-v16-environment-mediated-reliability-2026-12-11.md);
- [v17 critical novelty audit](novelty-audit-v17-esc-abstaineqa-robomemo-gamma-2026-12-11.md);
- [Gate F frozen task and oracle sweep](embodied-visual-stigmergy-gate-f-frozen-task-and-oracle-sweep-v0.1.md);
- [v0.3 condition-timing and yoked replay audit](condition-timing-and-yoked-replay-audit-v0.3.md);
- [donor-bank and exposure analysis plan](donor-bank-and-exposure-analysis-plan-v0.1.md);
- [independent oracle review operations](independent-oracle-review-operations-v0.1.md);
- [blinded oracle review packet v0.2](blinded-oracle-review-packet-v0.2.md).

If this master plan conflicts with a frozen protocol or source-code contract, do not silently override it. Create a versioned amendment and update the decision log.

## 11. Decision log

| Date | Decision | Status |
|---|---|---|
| 2026-12-12 | Treat environment-mediated, local-camera cue reliability as the only current conditional dissertation candidate | Conditional; not confirmed |
| 2026-12-12 | Keep broad stigmergy, generic VLM uncertainty/abstention, generic semantic communication and generic multi-agent provenance out of novelty claims | Accepted working boundary |
| 2026-12-12 | Treat SAFE/VLA-Tug work in the separate tug directory as an external single-agent baseline, not this repository's implementation | Scope clarification |
| 2026-12-12 | Do not authorize VLM/provider calls or physical actuation from this plan | Explicitly not authorized |
| 2026-12-12 | Resolve mixed repository identity before presenting this as one coherent dissertation codebase | Open P0 |

---

**Bottom line:** the repository is a promising model-free experimental harness plus a substantial but incomplete research audit. It is not yet a VLM result, a confirmed research gap, or a dissertation-ready validated method. The next highest-value work is independent oracle review, scope/version consolidation and formal literature screening—not adding a more elaborate agent architecture.
