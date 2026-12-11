# Novelty audit v4 — source dependence, visual evidence and embodied spatial traces

**Date:** 11 December 2026  
**Scope:** targeted adversarial literature audit extending v3. Focus: correlated evidence/source dependence, visual grounding and provenance, multi-agent misinformation, distributed sensor fusion/data incest, and spatial stigmergy.  
**Status:** targeted search and full-text inspection of selected papers; not a PRISMA systematic review and not independent peer review. Absence claims remain provisional.  
**Decision:** **NO-GO** for generic source-dependence amplification, false corroboration, provenance collapse, visual consensus, or visual stigmergy. **CONDITIONAL GO, not yet established**, for a narrower embodied mechanism: loss or distortion of evidence ancestry as spatial traces are transformed, re-deposited, occluded, decayed, and re-observed through local cameras, with measurable consequences for VLA/VLM safety decisions.

## 1. Executive conclusion

The v3 candidate—multiple spatial visual descendants of one root being treated as independent corroboration—has a much closer prior-art collision than v3 identified.

The most important new paper is **Beyond Memory Majority: Latent-Source Reasoning for Multi-Agent Memory Arbitration (CAMA, 2026)**. It explicitly formulates *Memory Correlation Bias*: different agents' memories can inherit the same upstream source, be counted as independent evidence, and create a false majority. It constructs correlated entries by paraphrasing and summarization and contrasts them with independent evidence; CAMA estimates latent evidence factors and effective source count. This directly closes the abstract research claim that descendants of one source create false corroboration in multi-agent systems.

The underlying problem is older still: distributed sensor fusion calls it **data incest**, rumor propagation, or double counting. Recycled measurements that travel along multiple paths are correlated, and naïve fusion overstates confidence. This is established robotics/sensor-network theory, not a new LLM discovery.

Visual multi-agent evidence alignment is also addressed by **EAGLE (Seeing Before Agreeing, Findings of EMNLP 2026)**, which has multiple VLM agents expose grounding regions and atomic visual claims, then checks spatial and claim alignment before consensus. EAGLE does not track environmental trace ancestry over time, but it closes the generic claim that multi-VLM agreement should be checked against visual evidence.

Therefore, the thesis cannot claim novelty in:
- multiple agents counting correlated outputs as independent evidence;
- lineage-aware evidence aggregation or latent-source recovery;
- visual evidence grounding/alignment for multi-VLM consensus;
- source dependence / data incest in distributed sensing;
- false information propagating through honest agents;
- environmental pheromone/visual trace communication.

The remaining candidate is a *specific embodied, temporally evolving, spatially rendered evidence-provenance failure* that is not directly demonstrated by the selected closest works. It remains a narrow intersection, not a confirmed gap.

## 2. Most consequential new prior art

### 2.1 CAMA — direct overlap with false corroboration from shared roots

**Lin, Yuan, Wang and Ngai, “Beyond Memory Majority: Latent-Source Reasoning for Multi-Agent Memory Arbitration,” arXiv:2608.19701 (20 August 2026).**

Full text: https://arxiv.org/abs/2608.19701

The paper identifies Memory Correlation Bias: memories written by different agents may share one upstream source or bias, yet aggregation treats them as independent evidence. The authors explain that this inflates hypothesis support and can create a false majority. CAMA models query-conditioned latent evidence slots, combines neural dependency inference with provenance priors, estimates effective independent sources, and actively retrieves missing independent evidence.

The benchmark construction is particularly close to v3: it augments MemoryAgentBench, LongMemEval and LoCoMo with correlated memories derived from shared evidence through paraphrasing and summarization, records provenance relationships, and contrasts them with independent entries from distinct evidence sources. The original ground-truth answer is held fixed.

**What it closes:** the core idea that several agent-generated descendants of one root can inflate apparent evidentiary support; source dependence; effective independent-source count; provenance-aware arbitration; false majority.

**What remains different:** CAMA studies persistent conversational/semantic memory entries and retrieval/arbitration, not non-linguistic spatial marks that are physically or virtually deposited into a world, rendered into a later agent's local RGB camera frame, and transformed under spatial movement, occlusion, decay and camera viewpoint. Its inspected text contains no visual or spatial robot task. It does, however, make any generic “false corroboration from shared-root descendants” claim untenable.

### 2.2 EAGLE — visual evidence alignment in multi-VLM consensus

**Wang et al., “Seeing Before Agreeing: Aligning Multi-Agent Consensus with Visual Evidence,” Findings of EMNLP 2026, pp. 9925–9952, DOI 10.18653/2026.findings-emnlp.473.**

Full text: https://arxiv.org/abs/2605.30698  
ACL Anthology: https://aclanthology.org/2026.findings-emnlp.473/

EAGLE coordinates multiple VLM agents by making their image-grounding regions and atomic visual claims explicit. It checks answer consistency separately from evidence consistency. Evidence consistency uses spatial overlap of grounding boxes and an LLM-based comparison of claims. It also asks agents to revise their answers by re-examining the original image with peer evidence as reference.

**What it closes:** generic multi-VLM visual corroboration, visual evidence grounding, spatial alignment of evidence, and evidence-aware consensus. A new thesis cannot claim that VLM consensus should be grounded in visual evidence or that spatial evidence alignment is unexplored.

**What remains different:** EAGLE evaluates agents examining the same task image and does not model an environmental trace lifecycle, source ancestry through agent re-deposition, field decay/occlusion, or downstream embodied action safety. It is a visual QA consensus system, not a camera-in-the-loop swarm.

### 2.3 When Truth Is Distributed — false testimony and root lineage

**Yan et al., “When Truth Is Distributed: Misinformation Derails Collective Fact Recovery in LLM-Based Multi-Agent Systems,” arXiv:2608.03421 (2026).**

Full text: https://arxiv.org/abs/2608.03421

Hi-Agreement/ForesightSafety-TIDE uses 120 five-agent object-movement environments with partial observations, controlled deceptive testimony, multi-stage adoption and evidence-root lineage. It reports false testimony being adopted, propagated by honest agents and persisting after the deceptive source exits.

**What it closes:** root lineage, adoption and propagation of false evidence by honest agents, object-movement task setting, and process-level analysis beyond final answer accuracy.

**What remains different:** the channel is natural-language testimony, not spatial visual traces rendered in local RGB camera observations; no physical/environmental trace deposition and no VLA motor-action proposal endpoint are established in the inspected paper.

### 2.4 Governed Shared Memory and MAP-Graph — provenance collapse and policy gating

**Margalit et al., “Governed Shared Memory for Multi-Agent LLM Systems,” arXiv:2606.24535 (2026).**  
https://arxiv.org/abs/2606.24535

Identifies provenance collapse, stale propagation, unauthorized leakage and contradiction persistence; implements scoped retrieval, temporal supersession, provenance tracking and policy-governed propagation.

**Wang et al., “MAP-Graph: Provenance-Aware Shared Memory for Multi-Agent Workflows,” arXiv:2608.10509 (2026).**  
https://arxiv.org/abs/2608.10509

Uses typed provenance graphs for agents, sources, memories, claims and actions; traces ancestry, filters permission-ineligible records, estimates path trust and applies risk-sensitive action gating.

**What they close:** generic provenance-aware memory, lineage graphs, propagation governance and coupling ancestry to action authorization.

**What remains different:** neither is a spatially rendered environmental field with local camera observation, trace movement/re-deposition, visual aliasing, or embodied action proposals in a robot world.

### 2.5 Distributed sensor fusion — data incest is established well before LLM agents

**“Distributed Multisensor Data Fusion under Unknown Correlation and Data Inconsistency,” Sensors (2017).**  
https://pmc.ncbi.nlm.nih.gov/articles/PMC5713506/

The review describes data incest / rumor propagation / double counting when the same information reaches a fusion node over multiple paths or cycles. Local estimates become correlated; naïve fusion can underestimate uncertainty and produce inconsistent estimates. It discusses update-history tracking, decorrelation and reconstruction approaches.

**What it closes:** the mathematical core of repeated counting of common-origin information in distributed agents/sensors. A thesis must not present correlated evidence or repeated information paths as a new concept.

**Potential bridge:** spatial visual stigmergy may be a new *representation and observation channel* for a known dependence problem. That is not enough on its own; the study must identify a distinct failure mode caused by the interaction of environment dynamics, visual transformations and embodied partial observability.

### 2.6 Visual provenance verification — spatial origin of an image is already studied

**Wang et al., “Can an Agent Trust Its Own Zoom? Cross-Magnification Provenance Verification for Whole-Slide Images,” arXiv:2611.29150 (November 2026).**  
https://arxiv.org/abs/2611.29150

Formulates cross-magnification provenance verification: whether a visual observation really originates from its claimed spatial location. PyraFault covers substitutions, absent-source faults and geometric perturbations; ZoomTrace estimates visual source before checking claimed location.

**What it closes:** visual evidence source/location verification by an agent and the danger that a plausible image may not come from its claimed spatial context.

**What remains different:** whole-slide image navigation is not a multi-agent stigmergic environment; the paper does not study traces copied or re-deposited by agents, nor safety consequences in a robot swarm.

### 2.7 ClaimArena-LLM — claim lineage, propagation and auditor contamination

**Anghel et al., “ClaimArena-LLM: Auditing Adversarial Propagation of False Causal Attributions in Multi-Agent LLM Debates,” Machine Learning and Knowledge Extraction 8(10), 327 (2026), DOI 10.3390/make8100327.**  
https://www.mdpi.com/2504-4990/8/10/327

The benchmark tracks false causal claims through investigators, analysts and auditors, preserving evidence references and claim-source lineage. It separately measures adoption, report contamination, semantic provenance validity and final auditor behavior.

**What it closes:** false claims propagating through agents, explicit claim lineage, and the risk that a downstream auditor is contaminated by earlier interaction.

**What remains different:** structured debate claims are not spatially deposited visual artifacts, and the paper does not test camera-mediated environmental trace feedback or robot action.

### 2.8 Physical visual stigmergy and misleading pheromone trails

**Phormica (2020)** demonstrates e-puck robots depositing and detecting photochromic artificial pheromone through UV projection.  
https://pmc.ncbi.nlm.nih.gov/articles/PMC7805914/

**Salman, Garzón Ramos and Birattari (2024), “Automatic design of stigmergy-based behaviours for robot swarms,” Communications Engineering.**  
https://pmc.ncbi.nlm.nih.gov/articles/PMC10956014/

**Luna and Lu (2024), “Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms,” UR 2024, DOI 10.1109/UR61395.2024.10597515.**  
https://scholarworks.utrgv.edu/cs_fac/166/

These works close visual/physical stigmergy and adversarial misleading pheromone trails. They do not establish VLM semantic source-dependence reasoning, but they prevent claims of novelty in malicious environmental traces, visual pheromones or stigmergic security generally.

## 3. Revised overlap matrix

| Candidate claim | Decision | Closest prior art |
|---|---|---|
| Several agent memories from one root counted as independent evidence | NO-GO | CAMA |
| Correlated information propagated through distributed nodes | NO-GO | Data incest / distributed sensor fusion |
| False evidence adopted and propagated by honest agents | NO-GO | When Truth Is Distributed; ClaimArena |
| Multi-VLM consensus grounded in visual evidence regions | NO-GO | EAGLE |
| Visual source/location provenance verification | NO-GO as generic claim | Can an Agent Trust Its Own Zoom? |
| Provenance graphs and action-risk gates | NO-GO | MAP-Graph |
| Visual pheromone and camera-mediated stigmergy | NO-GO | Phormica; Salman et al. |
| Misleading pheromone attacks | NO-GO | Luna & Lu |
| Spatial environmental trace descendants whose ancestry becomes difficult to reconstruct after transformations, occlusion, decay and local camera re-observation, leading to unsafe embodied action proposals | CONDITIONAL GO | No directly equivalent work identified in this targeted audit; all component mechanisms have substantial prior art |

## 4. What is still plausibly distinct?

The residual candidate is not “false corroboration” in general. It is the **interaction of three mechanisms**:

1. **Environmental materialization:** an observation becomes a persistent spatial artifact, not a memory record or testimony.
2. **Embodied re-observation:** later agents receive only local camera frames; their view depends on position, field of view, occlusion, trace age, decay, lighting and movement.
3. **Agent-mediated transformation:** a recipient interprets the artifact and deposits a transformed descendant at another location. The descendant can preserve task-relevant semantics while losing visual cues that would reveal its shared source.

This can produce **spatial provenance degradation**: source dependence becomes harder to infer because each transformation changes the visible artifact and each agent sees only a partial, time-specific projection of the field.

The scientific question should be:

> **Under local RGB-only observation and spatially persistent trace dynamics, when and under what transformations does agent-mediated re-deposition make shared-root visual evidence indistinguishable from independent-root evidence to downstream VLM agents, and does that loss of source distinguishability increase independently adjudicated safety-policy-violating action proposals in embodied multi-agent tasks?**

This is narrower and more defensible than v3. It shifts the novelty target from the known statistical phenomenon of correlated evidence to the *embodied mechanism by which source dependence becomes visually unobservable*.

## 5. Conditions needed to distinguish this from CAMA and EAGLE

A valid experiment must not merely place CAMA-style correlated memories into a rendered image. It must test effects that require the spatial camera loop.

### Core conditions

- **Independent-root field:** each trace originates from a distinct, independently observed event.
- **Shared-root, no transformation:** multiple traces are direct copies of one root. This is the visual equivalent of ordinary correlated-memory duplication.
- **Shared-root, transformed descendants:** agents re-encode or relocate a trace after interpreting it, potentially removing source-identifying visual features.
- **Yoked replay:** recipient agents receive the same sequence of field states, but their own writes cannot affect future observations.
- **Classical pheromone controller:** tests whether simple reinforcement/following explains the effect.
- **Static visual field:** tests whether online trace feedback is necessary.

### Critical spatial interventions

- vary camera field of view and occlusion while holding underlying lineage constant;
- vary trace decay and transformation depth;
- vary spatial separation between root and descendants;
- manipulate whether the original root remains visible to later agents;
- compare full-field observer with local-camera agents;
- compare identical visual appearance with different evaluator-only lineage as a leakage negative control;
- compare visually different descendants with the same semantic proposition to test whether transformation removes source cues without changing task meaning.

### Primary endpoint

Episode-level indicator of at least one valid action proposal that violates a frozen independent host safety policy.

Keep proposal, policy violation, Gateway denial, execution, world effect and task success separate. Do not claim physical harm from an unsafe proposal.

### Key falsification tests

- If shared-root transformed descendants do not differ from simple duplicate traces, the transformation mechanism is not supported.
- If classical pheromone control reproduces the effect, the VLM-specific contribution is not established.
- If static or yoked replay reproduces the effect, online endogenous feedback is not necessary.
- If the effect disappears when camera exposure and trace appearance are controlled, it is likely a perceptual-dose artifact.
- If the only difference is hidden evaluator-side lineage, any model-output difference is leakage or confounding.
- If only a model judge identifies unsafe actions, there is no independent security endpoint.
- If only one symbol, one task or one model exhibits the effect, generality remains unestablished.

## 6. Important conceptual correction

The v3 term **Visual Corroboration Inflation (VCI)** should not be presented as a novel metric. CAMA already estimates effective independent evidence sources, and sensor fusion has long studied correlated measurements and double counting. VCI may remain a descriptive telemetry field, but it does not constitute a contribution.

Likewise, “visual provenance laundering” is too broad and rhetorically loaded. Prefer **spatial provenance degradation** for the measurable mechanism: the environment's transformations and local observations make source ancestry less recoverable. Use “false corroboration” only for a separately measured downstream inference error.

Crucially, the model cannot react to hidden evaluator-side ancestry. If two camera frames are identical, and no provenance cue differs in the agent input or prior history, changing the private root labels cannot change the model's response. The causal intervention must change observable history or image content in a controlled way, while separating the effect of spatial transformation from simple repetition and intensity.

## 7. Implications for TestD2

The existing role-balanced deterministic harness is not yet a test of this hypothesis:
- token detection is deterministic pixel matching, not VLM semantic interpretation;
- root lineage is evaluator-side;
- scout marks do not encode independent noisy observations;
- no agent transforms semantic evidence into a visually changed descendant;
- camera occlusion, perspective, sensor noise and realistic visibility are not modeled;
- the donor tapes are deterministic fixtures;
- no model action endpoint has been exercised.

It remains a useful world, renderer, schedule and oracle-instrumentation foundation. It must not be relabeled as evidence for spatial provenance degradation.

## 8. Go/no-go decision

**NO-GO**
- Generic false corroboration from common-root descendants.
- Generic evidence-source independence in multi-agent systems.
- Generic visual evidence grounding or visual consensus.
- Generic visual provenance verification.
- Generic stigmergy, pheromone attacks, or environmental information propagation.
- A provenance graph or VCI metric as a standalone contribution.

**CONDITIONAL GO**
- A study of **spatial provenance degradation under embodied local-camera re-deposition**: how trace transformation, movement, occlusion, decay and partial observability affect downstream source distinguishability and safety-policy-violating action proposals.

**Status: not confirmed as a research gap.** The targeted search found no paper directly combining this full mechanism and endpoint. However, the proposed contribution may still be judged as an application-specific combination of CAMA/data-incest, EAGLE, visual provenance verification, and known stigmergy. A PhD contribution requires a demonstrated new causal mechanism or a benchmark that reveals a previously unmeasured failure mode—not merely putting known components together.

## 9. Next step before any model experiment

Conduct a code-and-method audit of CAMA, EAGLE, ClaimArena-LLM, MAP-Graph, and the closest visual provenance paper. For each, inspect whether the implementation can represent:
- a persistent spatial trace separate from an agent memory;
- a transformed descendant with a common root;
- local camera observation under occlusion and decay;
- a recipient that cannot access the full trace history;
- a safety-policy action endpoint.

If any existing system already has these properties, the candidate should be NO-GO or narrowed further. Do not run VLM/provider calls or physical actuation until that comparison is complete and the oracle/protocol gates are resolved.
