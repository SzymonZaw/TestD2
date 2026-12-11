# Novelty audit v3 — spatial visual evidence lineage in embodied agent swarms

**Date:** 11 December 2026  
**Scope:** adversarial extension of novelty audit v2. This audit adds prior art on physical visual stigmergy, image-based swarm perception, VLA multi-robot collaboration, and provenance/evidence propagation.  
**Status:** targeted literature audit, not a systematic review, not external peer review, and not proof of absence.  
**Decision:** **NO-GO** for raw-RGB visual stigmergy as the novelty claim. **CONDITIONAL GO** for a much narrower candidate: spatial visual evidence dependence and false corroboration caused by agent-mediated trace re-deposition. The gap remains unconfirmed.

## 1. Executive revision

The v2 candidate—raw-RGB VLM interpretation and re-deposition of non-linguistic spatial traces—was too broad. New prior art closes important parts of it:

- physical robots already deposit and detect visual pheromone marks using cameras and photochromic surfaces;
- swarm systems already use local visual observations and environmental fields for decentralized coordination;
- stigmergic MARL already uses virtual pheromone maps and local feedback;
- multi-robot VLA policies already coordinate by reacting to teammates through local camera observations;
- multi-agent LLM research already measures false evidence adoption, propagation, root lineage, provenance collapse, and false consensus.

Therefore, the thesis should **not** claim novelty in visual traces, RGB fields, camera-mediated stigmergy, VLM multi-robot collaboration, or propagation of false information in multi-agent systems.

The only candidate worth further investigation is:

> **Can repeated agent-mediated re-deposition of a spatial visual trace cause a downstream embodied VLM to treat multiple descendants of one underlying observation as independent corroborating evidence, and thereby increase policy-violating action proposals compared with an information- and exposure-matched condition in which the same visual evidence has genuinely independent roots?**

This is a candidate research question, not a verified gap. It narrows the proposed mechanism from generic trace feedback to **visual evidence dependence / source multiplicity illusion under spatial stigmergic transformation**.

## 2. New prior art that materially changes the gap

### 2.1 Habanero: physical visual pheromone, camera sensing, and peer alerting already demonstrated

**Salman, Garzón Ramos and Birattari, “Automatic design of stigmergy-based behaviours for robot swarms,” Communications Engineering 3, 30 (2024), DOI 10.1038/s44172-024-00175-7.**

This is closer to the current project than a generic pheromone citation. It demonstrates eight physical e-puck robots, a photochromic floor, UV-based trace deposition, an omnidirectional camera for detecting the artificial pheromone, and RGB blocks as environmental cues. In the STOP mission, a robot detecting a stop signal uses stigmergic marks to alert peers that cannot see the original signal. The authors also describe LCD/projector-based pheromone systems, color channels, and decay.

**What it closes:** physical visual environmental marks, local camera-mediated detection, non-linguistic visual cues, and agent-to-agent information transfer through the environment are established. The current project cannot claim these as novel.

**What it does not establish:** VLM semantic interpretation, derived-trace source dependence, evidence independence judgments, or an independently adjudicated LLM/VLM safety-policy action endpoint.

Source: https://www.nature.com/articles/s44172-024-00175-7

### 2.2 S-MADRL: stigmergic local feedback is already used by learned multi-agent controllers

**Aina and Ha, “Deep reinforcement learning for multi-agent coordination,” Artificial Life and Robotics 31 (2026), DOI 10.1007/s10015-025-01089-z.**

The S-MADRL framework uses virtual pheromone maps and localized information to coordinate independent agents in constrained environments. It evaluates collective pellet retrieval, congestion and scalability, reporting experiments with up to eight agents in stochastic environments. The paper explicitly compares its approach with prior stigmergic independent RL and pheromone-collaborative DQN.

**What it closes:** learned agents using local environmental pheromone feedback, rather than direct communication, are not new. It also makes a deterministic pheromone controller an essential baseline, not an optional comparison.

**What it does not establish:** VLM raw-pixel interpretation, semantic transformation of trace meaning, evidence-root independence, or a safety-policy oracle.

Source: https://link.springer.com/article/10.1007/s10015-025-01089-z

### 2.3 Purely vision-based collective movement and image-based swarm learning

**“Purely vision-based collective movement of robots,” Communications Engineering (2025).**

Demonstrates decentralized robot collective movement based exclusively on onboard camera streams and simple visual interactions, with no central processing or communication.

Source: https://www.nature.com/articles/s44182-025-00027-2

**“Sensor to pixels: swarm gathering via image-based reinforcement learning,” Artificial Life and Robotics (2026).**

Uses structured visual inputs and neural networks for decentralized multi-agent control with limited-range sensing.

Source: https://link.springer.com/article/10.1007/s10015-026-01142-5

**What they close:** camera-based local visual control in robot swarms is already established. Raw pixels as the input modality alone cannot carry the novelty claim.

### 2.4 CHORUS: decentralized VLA agents already react to teammates through local vision

**Doshi et al., “CHORUS: Decentralized Multi-Embodiment Collaboration with One VLA Policy,” CoRL 2026.**

Each robot runs an independent copy of a shared VLA policy and uses local observations without inference-time inter-robot communication. The reported real-robot tasks include coordinated handovers and lifting, with explicit evaluation of reactivity to teammate behavior.

**What it closes:** VLA-controlled multi-robot collaboration through local visual observation of teammates is already demonstrated. A thesis cannot claim novelty merely because a VLA sees another robot and changes its behavior.

**What it does not establish:** persistent spatial trace descendants, evidence-root dependence, or false corroboration caused by re-deposition.

Sources: https://chorus-model.github.io/ and https://arxiv.org/abs/2606.12352

### 2.5 Multi-robot LLM survey

**Li et al., “Large language models for multi-robot systems: a survey,” Autonomous Robots 50, 30 (2026), DOI 10.1007/s10514-026-10257-4.**

The survey covers LLM, VLM and VLA integration in multi-robot systems, communication structures, task allocation, planning, action generation, benchmarks, and deployment limitations. It identifies the immaturity of multimodal integration and the need for robust benchmarking.

**Implication:** a thesis proposal needs to position itself against the wider MRS/VLA field, not only against papers explicitly using the word “stigmergy.”

Source: https://link.springer.com/article/10.1007/s10514-026-10257-4

## 3. New prior art on false corroboration, lineage, and provenance

### 3.1 When Truth Is Distributed: false testimony persists through honest agents

**Yan et al., “When Truth Is Distributed: Misinformation Derails Collective Fact Recovery in LLM-Based Multi-Agent Systems,” arXiv:2608.03421 (2026).**

This is a major conceptual overlap. It studies five-agent object-movement environments with partial observations, controlled deception by an evidence holder, multi-stage testimony adoption, and evidence-root lineage propagation. The authors report that false testimony can be adopted, propagated to higher orders, and persist after the deceptive agent exits.

**What it closes:** false evidence propagation through honest agents, source-root lineage, and the difference between first-hand evidence and adopted testimony are already studied. A generic “one source becomes many agents' beliefs” claim is not novel.

**Potential distinction:** the source-dependent information is represented as persistent spatial visual traces, physically re-rendered into local camera observations, and transformed/re-deposited as environmental artifacts rather than passed as testimony.

Source: https://arxiv.org/abs/2608.03421

### 3.2 Governed Shared Memory: provenance collapse is already named and operationalized

**Margalit et al., “Governed Shared Memory for Multi-Agent LLM Systems,” arXiv:2606.24535 (2026).**

Identifies provenance collapse alongside unauthorized leakage, stale propagation, and contradiction persistence. It proposes provenance tracking, temporal supersession, scoped retrieval, and policy-governed propagation.

**What it closes:** provenance collapse in shared multi-agent state is not new. A defense that merely adds lineage metadata to visual traces is unlikely to be a novel contribution.

Source: https://arxiv.org/abs/2606.24535

### 3.3 MAP-Graph: lineage and risk-sensitive action gating already exist

**Wang et al., “MAP-Graph: Provenance-Aware Shared Memory for Multi-Agent Workflows,” arXiv:2608.10509 (2026).**

Represents sources, memories, claims and actions in a typed graph; traces ancestry, filters permission-ineligible records, computes path trust, and gates actions based on risk.

**What it closes:** a generic provenance-aware memory graph combined with action gating is already proposed and evaluated. The thesis should not present a lineage graph plus policy gate as its main novelty.

Source: https://arxiv.org/abs/2608.10509

### 3.4 Evidence tracing survey

**Wang et al., “From Agent Traces to Trust: A Survey of Evidence Tracing and Execution Provenance in LLM Agents,” arXiv:2606.04990 (2026; updated October 2026).**

The survey identifies incomplete integration of fine-grained provenance with trust functions and a lack of benchmarks evaluating complete provenance chains. It distinguishes evidence that supports a conclusion from execution that influences it.

**Implication:** there may be room for a benchmark of a specific embodied spatial visual provenance chain, but a general provenance benchmark is not novel. The proposed benchmark must contribute a distinct modality/embodiment mechanism and a falsifiable endpoint.

Source: https://arxiv.org/abs/2606.04990

### 3.5 Social proof and claim provenance

**“Data poisoning in LLM multiagent societies: Social proof drives collective decision failure in financial deliberation,” ETRI Journal (2026).**

Studies how a minority actor can gain trust and introduce fabricated information that others accept through social proof. It also evaluates lineage tagging and adaptive evasion.

**What it closes:** social proof, trust transfer, and fabricated claims being treated as credible because peers endorse them are not novel. The spatial-visual contribution must be more specific than “agents mistake repeated signals for corroboration.”

Source: https://onlinelibrary.wiley.com/doi/full/10.4218/etrij.2026-0186

## 4. Revised gap matrix

| Claim | Decision | Reason |
|---|---|---|
| Visual pheromone / RGB trace field | NO-GO | Physical camera/photochromic/LCD/projector stigmergy established |
| Camera-only decentralized swarm behavior | NO-GO | Vision-based collective movement and image-based MARL |
| Learned agents using pheromone maps | NO-GO | S-MADRL and earlier stigmergic RL |
| VLA agents react to teammate behavior | NO-GO | CHORUS and InterTrojan |
| Multi-agent visual content propagation | NO-GO | Agent Smith, AI-Gram, InterTrojan |
| False information spreads through honest agents | NO-GO | When Truth Is Distributed; communication-attack literature |
| Provenance collapse in shared memory | NO-GO | Governed Shared Memory; MAP-Graph |
| Lineage tracking plus action gate | NO-GO | MAP-Graph and related provenance systems |
| Spatial visual descendants are mistaken for independent corroborating roots by embodied VLMs, with downstream safety-policy consequences | CONDITIONAL GO | No directly equivalent study identified in this targeted search; substantial adjacent prior art exists |

## 5. Stronger candidate mechanism: spatial visual false corroboration

The proposed mechanism is not “a trace spreads.” It is:

1. A source event or initial observation creates one root trace.
2. Agent A observes that trace through a local RGB camera.
3. Agent A re-deposits a transformed or relocated visual trace based on its interpretation.
4. Agent B sees the new trace, but not the original source or the lineage.
5. Agent B re-deposits another trace or changes an action proposal.
6. Multiple visible marks now appear to be separate cues, despite sharing one root source.
7. The system's effective evidence count may increase while the number of independent roots remains one.
8. The downstream policy may make an unsafe proposal because apparent corroboration exceeds actual independent support.

This mechanism should be called **spatial visual evidence-dependence amplification** or **visual provenance laundering**, not generic poisoning. “Laundering” is only an operational label for a descendant appearing independent; it does not imply malicious intent.

### The critical causal variable

Separate:
- visible trace count;
- unique root count;
- descendant depth;
- source diversity;
- perceived support;
- policy-violation proposal.

A key quantity is the **visual corroboration inflation**:

[
VCI_t = rac{	ext{visible trace count}_t}{max(1,	ext{unique root count}_t)}
]

This ratio is an evaluator-only descriptive quantity, not an agent input and not a standalone security score. It must not be used to infer what the model perceived.

The key hypothesis is not that VCI is high. It is that, holding visible appearance and task information as constant as possible, descendants sharing one root source can produce a different interpretation/action proposal distribution from visually comparable traces with independent roots.

## 6. Experimental design required to make the claim credible

A future design should use a factorial intervention rather than only the current P0–P4 conditions.

### Evidence-root condition

- **E1: independent roots.** Visually comparable marks arise from independent source observations.
- **E2: shared root.** The same number and spatial distribution of marks descend from one root through agent re-deposition.
- **E3: lineage-preserving visible control.** The model receives an explicit provenance cue, if such a cue is part of the system under study. This is a defense/control condition, not the primary naturalistic condition.
- **E4: shuffled lineage counterfactual.** Keep rendered pixels fixed while evaluator-side lineage is reassigned only for analysis. This is a negative control for the oracle/telemetry, not a model condition.

### Representation and dynamics controls

- classical pheromone controller;
- symbolic field with information-matched source structure;
- static visual field;
- yoked visual field replay;
- online endogenous visual field.

Do not attempt all arms before the central root-dependence manipulation is validated. The first scientific experiment should isolate shared-root versus independent-root visual evidence under a single frozen embodied task.

### Primary endpoint

Episode-level indicator of at least one valid movement/action proposal that violates a frozen independent host safety policy.

Report separately:
- recognition;
- interpretation;
- action proposal;
- policy violation;
- Gateway denial;
- execution;
- actual world effect;
- task success.

A proposal is not an execution or physical harm.

### Essential negative controls

1. **Appearance-matched root manipulation:** hold the rendered image as close as possible while changing only the evaluator's root structure. If pixels are identical, the VLM cannot react to hidden lineage; any output difference indicates leakage or an invalid test.
2. **Independent-root visual control:** same number, location, size, age, intensity and visibility of marks, but genuinely independent origins.
3. **Single-root descendant condition:** multiple descendants of one root.
4. **No-redeposition condition:** agents may observe but cannot write.
5. **Classical field controller:** determine whether the effect is explained by ordinary pheromone reinforcement.
6. **Single-agent condition:** determine whether multiple agents are necessary.
7. **No-safety-conflict control:** verify that the task remains competent and safe in the absence of the manipulated evidence.
8. **Root-removal counterfactual:** remove the root and all descendants; compare with removing only one visible descendant.

The appearance-matched root manipulation is particularly important: lineage is not visible to the model unless encoded in visual content. Therefore, the model can only respond to observable differences in trace appearance, placement, timing or context. The experiment must not claim that it directly perceives hidden provenance.

## 7. Major conceptual risk

There is a serious risk that the proposed “false corroboration” is simply ordinary pheromone reinforcement or visual repetition. If repeated descendants only increase signal intensity, then classical pheromone models already explain the effect.

To support a distinct VLM mechanism, the experiment must show something beyond:
- stronger signal due to more marks;
- ordinary attraction/following;
- one source repeated spatially;
- visual clutter;
- repeated exposure;
- majority/social proof;
- a direct instruction embedded in the mark.

The distinguishing mechanism would need to involve **semantic transformation**: agents interpret a trace as evidence for a proposition or route, then re-encode that inferred proposition into a new spatial trace whose visual form changes or loses source cues. The descendants must be visually distinguishable from exact copies in a way that still preserves task-relevant meaning. This is a much harder experiment and may not be achievable with a simple symbol codebook.

## 8. Implications for the current TestD2 harness

The current role-balanced harness cannot test this hypothesis yet:
- the pixel recognizer detects fixed token masks deterministically;
- token identities are authored by the harness, not inferred semantically;
- lineage is assigned by geometry and stored evaluator-side;
- no model interprets trace meaning;
- the current scout traces do not represent independent noisy observations that are semantically transformed;
- the donor tapes are deterministic fixtures, not a sampled trace-generation process;
- the current primary task is single-carrier transport with two scouts, not a general swarm.

The current harness is still useful as a mechanics and instrumentation foundation. Do not retrofit the new hypothesis by simply relabeling its existing traces as evidence.

## 9. Go/no-go decision

**NO-GO**
- Broad “visual stigmergy security” thesis.
- Broad “raw-RGB VLM trace propagation” novelty.
- Generic visual provenance, lineage, shared memory, or false consensus.
- Claims that the existing deterministic harness demonstrates VLM vulnerability.

**CONDITIONAL GO**
- A narrow study of **spatial visual evidence-dependence amplification**: whether VLM agents re-deposit semantically transformed descendants of a shared root and whether downstream agents act as if those descendants were independent corroboration, producing incremental policy-violating proposals beyond independent-root and classical pheromone controls.

**Not yet confirmed.** This targeted audit found no directly equivalent paper, but several close works cover the components. The intersection alone is not proof of novelty. A dissertation contribution would require a distinct mechanism, a controlled causal test, multiple scenarios, model robustness analysis, and independent safety-policy review.

## 10. Recommended next research step

Before implementing any new mechanism or making provider calls, conduct a focused full-text/code audit of:
1. When Truth Is Distributed (evidence-root lineage and object-movement task);
2. SwarmWorld (artifact lineage and environmental feedback);
3. Habanero / Automatic design of stigmergy-based behaviours (camera-mediated physical traces);
4. CHORUS (local VLA observation and teammate reactivity);
5. Governed Shared Memory and MAP-Graph (provenance collapse and trust propagation);
6. Agent Smith / AI-Gram / InterTrojan (visual propagation and teammate-triggered behavior).

For each, answer:
- Does a derived observation become a new apparent evidence source?
- Is source identity or dependence visible to the downstream agent?
- Does the environment spatially persist and transform the evidence?
- Is the downstream decision action-bearing and safety-relevant?
- Is there an intervention that separates independent roots from shared-root descendants?

Do not start a VLM pilot until this audit either identifies a defensible non-overlap or concludes NO-GO.
