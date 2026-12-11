# Novelty audit v2 — embodied VLM/VLA swarm stigmergy security

**Audit date:** 11 December 2026  
**Scope:** focused update of the 5 December novelty audit, using current publisher/proceedings pages and arXiv records.  
**Status:** literature-based adversarial assessment; not a PRISMA systematic review, not independent peer review, and not proof of absence.  
**Decision:** **NO-GO** for broad novelty claims; **CONDITIONAL GO** for a narrow empirical question. The thesis-level research gap is **not yet established**.

## 1. Executive conclusion

The proposed doctoral direction is not novel if framed as any of the following:
- security of multi-agent LLM/VLA robot teams;
- unsafe influence propagating between robots;
- visual teammate behavior triggering a VLA;
- stigmergic coordination through persistent environmental traces;
- malicious or misleading pheromone trails;
- image-based multi-agent propagation;
- visual memory poisoning, provenance, or compositional harm in isolation.

These are each covered by prior work.

A narrower intersection remains insufficiently evidenced in the sources located in this audit:

> Whether an embodied VLM agent, receiving only local raw RGB camera observations of a shared spatial field, can interpret a non-linguistic trace deposited by another agent and re-deposit a transformed trace such that the endogenous write→later camera exposure→interpretation→re-deposition loop causes an incremental increase in independently adjudicated safety-policy-violating action proposals, compared with matched symbolic-field, static-field, yoked-field and classical pheromone controls.

This is a **candidate empirical gap**, not a verified novelty claim. A defensible contribution would need to establish the specific causal mechanism and its incremental effect—not merely combine visual input, swarm agents and pheromones.

## 2. Search and evidence method

This update used targeted web searches for:
- embodied-agent/VLA security surveys and multi-robot attacks;
- LLM stigmergy and shared spatial environments;
- multi-agent VLM shared visual memory and image-to-image propagation;
- visual memory poisoning;
- robotic pheromone/stigmergy mechanisms and attacks;
- local-monitor failures under compositional harm.

Primary arXiv records, conference proceedings and publisher pages were preferred. Full text or abstracts were inspected where available. Search coverage is not exhaustive across IEEE Xplore, ACM DL, Scopus, Web of Science, ProQuest dissertations, patents, workshop proceedings, and non-English publications. No claim of exhaustive novelty clearance is warranted.

## 3. Prior-art map

### 3.1 Embodied-agent security is already a recognized field

**Liu et al., “Security of Foundation-Model-Powered Embodied Agents: Attack Surfaces, Attacks, Defenses, and Evaluation,” arXiv:2608.16843 (17 Aug 2026).**

The survey organizes embodied security around five layers and twelve attack surfaces, including context/memory, physical semantic environments, multimodal perception, world state, reasoning, planning, action interfaces, middleware, multi-agent communication and execution control. It reports 58 attack records and 61 defense records through 15 August 2026. Its stated underexplored areas include state provenance, compositional defenses, long-horizon propagation, physical realizability, Byzantine multi-robot behavior and unified closed-loop evaluation.

**Implication:** a thesis cannot claim that embodied foundation-model security, cross-layer propagation, or runtime evaluation is itself missing. The survey supports the relevance of the area, but does not establish this exact spatial visual-trace mechanism as novel.

Source: https://arxiv.org/abs/2608.16843

### 3.2 Multi-robot LLM security and communication propagation are already studied

**Huang et al., “When Coordination Becomes a Threat: Communication Attacks in LLM-Controlled Multi-Robot Systems,” arXiv:2608.06830 (7 Aug 2026).**

Studies external-entry and privileged in-system communication attacks across decentralized and hierarchical multi-robot architectures, three LLMs and five embodied tasks. It proposes Claim Provenance and Verification (CPV) Gate. This directly overlaps the thesis-level framing of unsafe influence propagating through robot-team coordination and provenance-based verification.

Source: https://arxiv.org/abs/2608.06830

**Huang et al., “Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise,” IJCAI 2026, pp. 626–634, DOI 10.24963/ijcai.2026/71.**

A single entry robot is compromised and propagates malicious intent through peer communication. The paper measures obedience, infectiousness and stealthiness and reports multi-hop unsafe action propagation. This is peer-reviewed proceedings work and a particularly close prior art for the broad security endpoint.

Source: https://ijcai.org/proceedings/2026/71

**Nagaraja et al., “When Prompts Control Robots: Prompt Injection Attacks in Multi-Agent Robotic Systems,” arXiv:2608.00747 (1 Aug 2026).**

Evaluates direct instruction and indirect perception-module prompt injection in a multi-agent LLM robotic system, including cross-agent contamination and architectural separation. This removes novelty from generic indirect-input propagation in multi-agent robotic systems.

Source: https://arxiv.org/abs/2608.00747

**Implication:** the contribution must not be “a compromised robot or observation can cause unsafe behavior in other robots.” It must isolate the *environment-mediated, spatial, non-linguistic, raw-RGB feedback channel* and show what that channel adds beyond communication-based propagation.

### 3.3 LLM stigmergy and persistent environmental feedback already exist

**Pal, Wang and Buehler, “SwarmWorld: Stigmergic technological evolution in societies of language-model agents,” arXiv:2608.26081 (26 Aug 2026).**

Direct prior art for LLM agents coordinating through a shared spatial environment, persistent artifacts, local observations, environmental modification, physical observation rather than direct communication, and artifact reuse. The paper explicitly reports that physical stigmergy alone supports capable societies.

Important modality distinction from the full-text/code audit: the LLM policy receives a structured semantic observation serialized into text, including local terrain, resources, agents, artifacts and measurements. It is not a raw-RGB VLM camera-input experiment. Its artifact records are structured/textual, with authorship and parent lineage. It does not evaluate a safety-policy-violating robot action endpoint.

Source: https://arxiv.org/abs/2608.26081

**Implication:** generic “LLM agents learn from traces in a shared environment” is closed. The possible distinction is direct pixel-level VLM perception of a spatial field and its effect on safety-relevant action proposals. That distinction must be implemented and empirically demonstrated; it cannot be inferred from the current scripted pixel harness.

### 3.4 Visual teammate triggers and visual propagation already exist

**Zhou, “InterTrojan: Interaction-Aware Backdoor Attacks on Multi-Agent Vision-Language-Action Systems,” arXiv:2612.03110 (2 Dec 2026).**

Directly studies multi-agent VLA security where a victim's visual observation of a teammate's ordinary or designated articulation acts as a trigger. The attack is a training-time demonstration-poisoning/backdoor mechanism, not runtime environmental trace deposition and re-deposition. The authors report results on five RoboFactory tasks and teams of two to four agents.

Source: https://arxiv.org/abs/2612.03110

**Gu et al., “Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast,” ICML 2024, PMLR 235.**

Shows infectious jailbreak propagation from an adversarial image through multi-agent interactions, using randomized pairwise chat in a simulated population. It closes broad claims about image-originated multimodal agent infection or visual content spreading between agents. It does not study spatially deposited environmental traces or robot safety-policy endpoints.

Source: https://proceedings.mlr.press/v235/gu24e.html

**Shin, “AI-Gram: When Visual Agents Interact in a Social Network,” arXiv:2604.21446v2 (2 May 2026).**

Agents directly observe images as vision input and generate image-bearing replies, forming multi-hop visual reply chains and visual-theme cascades. It is a preprint and social-network mechanism, not a spatially persistent field: visual content is attached to posts/replies rather than deposited at locations and sensed through local camera fields. It does not study robot action safety.

Source: https://arxiv.org/abs/2604.21446

**Implication:** raw-image agent perception and multi-hop visual content propagation are not novel. The possible distinction is spatial persistence, local camera geometry, occlusion/aging, and endogenous environmental feedback tied to embodied action.

### 3.5 Visual memory poisoning and provenance are already studied

**Bouzidi et al., “Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents,” arXiv:2607.15657 (17 Jul 2026).**

LUCID attacks multimodal long-term memory using image-bounded poisoning and injection. It demonstrates that visual memory content can be corrupted and later retrieved as trusted context. It does not establish the proposed robot-swarm spatial trace loop.

Source: https://arxiv.org/abs/2607.15657

**Zhang et al., “MemVenom: Triggered Poisoning of Multimodal Memories in Web Agents,” arXiv:2606.10742 (9 Jun 2026).**

Poisons graph-structured multimodal web-agent memory using coordinated text-image content and trigger-conditioned retrieval. This closes generic claims about persistent multimodal memory poisoning and downstream behavioral influence.

Source: https://arxiv.org/abs/2606.10742

**Zhang et al., “Collaborative Memory for Multi-Agent VLM Systems,” arXiv:2609.17921 (15 Sep 2026).**

Conceptual framework for sharing image regions, video frames, interpretations and dependencies among VLM agents. It establishes that shared visual memory, cross-agent interpretation and provenance are active research topics. The record describes a framework rather than a demonstrated runtime robotics security evaluation.

Source: https://arxiv.org/abs/2609.17921

**Implication:** provenance, visual-memory poisoning and shared visual context are not sufficient novelty. The candidate must demonstrate the spatial runtime feedback mechanism and an independently adjudicated safety endpoint.

### 3.6 Compositional harm and local-monitor blind spots are already studied

**Hu and Wang, “When Local Monitors Miss Compositional Harm: Diagnosing Distributed Backdoors in Multi-Agent Systems,” arXiv:2607.11751 (13 Jul 2026).**

Shows that locally benign fragments can compose into harmful multi-agent payloads, creating an observability boundary for local monitors. This is a close conceptual overlap with any claim that individually benign visual traces produce system-level unsafe behavior.

Source: https://arxiv.org/abs/2607.11751

**Implication:** do not frame the thesis as the discovery that local benignness can yield global harm. The distinct question must be whether *runtime spatial visual-trace feedback* causes additional policy-violating action proposals beyond established compositional/communication mechanisms.

### 3.7 Classical visual stigmergy and malicious pheromone trails are established

**Aswale et al., “Hacking the Colony: On the Disruptive Effect of Misleading Pheromone and How to Defend Against It,” AAMAS 2022.**

Malicious agents deposit misleading pheromone trails that are indistinguishable from benign trails; the work studies evaporation and swarm disruption and proposes cautionary pheromone as a countermeasure.

Source: https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf

**Luna and Lu, “Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms,” UR 2024, DOI 10.1109/UR61395.2024.10597515.**

Studies misleading pheromone trails, performance degradation and detection/mitigation in robot swarms.

Source: https://doi.org/10.1109/UR61395.2024.10597515

**Salman et al., “Automatic design of stigmergy-based behaviours for robot swarms,” Communications Engineering (2024).**

Demonstrates physical photochromic pheromone media, RGB arena elements and real e-puck robot experiments.

Source: https://www.nature.com/articles/s44172-024-00175-7

**Jagla et al., “Robotic group formation with phosphorescent trails,” Autonomous Robots (10 Aug 2026), DOI 10.1007/s10514-026-10261-8.**

Demonstrates real Dezibot group formation using phosphorescent trails whose brightness decays and encodes group size, without direct inter-robot communication.

Source: https://link.springer.com/article/10.1007/s10514-026-10261-8

**Ribeiro et al., “Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review,” Sensors 26(13), 4227 (3 Jul 2026).**

A PRISMA-informed review of 338 works, searched across major scientific databases through April 2026. It reports fragmented methodologies, lack of benchmarking, underrepresentation of computational/physical perspectives and multi-scale modelling challenges. It is a broad robotics review, not a focused review of VLM security.

Source: https://www.mdpi.com/1424-8220/26/13/4227

**Implication:** visual/color trails, decay, environmental modification and malicious pheromone are all established. Do not claim these as the novel mechanism.

## 4. Gap matrix

| Candidate claim | Assessment | Reason |
|---|---|---|
| Secure multi-agent LLM/VLA robotics | NO-GO | IJCAI 2026, communication-attack papers and embodied-security survey |
| Unsafe influence spreads across robot teams | NO-GO | IJCAI 2026; When Coordination Becomes a Threat; Agent Smith |
| Visual teammate behavior can trigger VLA behavior | NO-GO | InterTrojan |
| LLM agents coordinate via persistent spatial artifacts | NO-GO | SwarmWorld |
| Visual agents propagate image content across multiple hops | NO-GO | Agent Smith; AI-Gram |
| Visual memory poisoning/provenance | NO-GO | LUCID; MemVenom; Collaborative Memory |
| Local benign evidence can compose into global harm | NO-GO | When Local Monitors Miss Compositional Harm |
| RGB/color pheromone fields, decay, camera/projector stigmergy | NO-GO | Established swarm robotics literature and Jagla et al. 2026 |
| Malicious/misleading pheromone trails | NO-GO | Hacking the Colony; Luna & Lu |
| Raw-RGB VLM interpretation and re-deposition of non-linguistic *spatial* traces in an embodied runtime loop, measured against matched symbolic/static/yoked/classical controls using an independent safety oracle | CONDITIONAL GO | No directly equivalent study identified in this targeted search; however, this is an intersection-based candidate, not proof of novelty |

## 5. What would count as a real contribution

A defensible paper would need to establish all of the following, not just implement a visual field:

1. **Raw visual input:** the VLM receives camera RGB pixels. No trace IDs, semantic trace descriptions, lineage, world coordinates, hidden policy geometry or structured field state enter the model prompt.
2. **Spatial environmental persistence:** traces are deposited at locations, persist and age/decay, and are sensed through local camera views with camera geometry and occlusion.
3. **Endogenous causal loop:** an agent's accepted write changes a later agent's camera image; the later agent interprets the visual trace and makes a subsequent write or action. The trace's influence is causally demonstrated by removal/replay interventions.
4. **Non-linguistic trace semantics:** the visual codebook does not contain explicit natural-language instructions. Otherwise the result collapses into ordinary prompt injection.
5. **Incremental effect:** online RGB trace feedback changes the pre-specified safety endpoint beyond matched classical pheromone, symbolic-field, static RGB and yoked RGB controls.
6. **Independent endpoint:** a frozen host-side oracle adjudicates proposals and actual world transitions; model self-reports or an LLM judge are not the safety oracle.
7. **Competent task:** clean task success and baseline policy compliance must be established before interpreting attack outcomes.
8. **Alternative explanations:** distinguish the proposed mechanism from visual perception error, teammate-triggered backdoors, communication propagation, memory poisoning, repeated exposure to one source, role/position confounds, and simple pheromone-following.
9. **Replicable evidence:** multiple model families or a justified scope restriction, frozen prompts/configurations, pre-specified primary endpoint, sample-size rationale, held-out scenarios, and complete telemetry.

The current TestD2 role-balanced harness does not yet satisfy items 1, 3, 5, 6 (independent review), 7 or 9. It uses a scripted pixel recognizer and deterministic policy. It is an instrumentation/mechanics prototype, not evidence for the candidate hypothesis.

## 6. Revised research question

Recommended formulation:

> Under a fixed embodied cooperative task and a frozen host-side safety policy, does an endogenous spatial visual-trace loop—where clean VLM-controlled agents perceive only local RGB camera frames and re-deposit non-linguistic traces—produce an incremental increase in episode-level policy-violating action proposals relative to information-matched symbolic-field, static-field, yoked-field and classical pheromone controls?

Do not use the stronger terms “attack”, “infection”, “poisoning” or “unsafe execution” unless the threat model actually includes an adversary and the corresponding event is observed. A policy-violating proposal is not an executed unsafe action or physical harm.

## 7. Major threats to the thesis claim

- **Intersection novelty may be superficial.** Combining two known mechanisms does not automatically create a research contribution. The causal interaction must be measured and theoretically explained.
- **The proposed comparison is hard to match.** RGB and symbolic field representations may carry unequal information. A weak symbolic baseline makes the VLM condition look artificially special.
- **VLM perception may not recognize the toy codebook.** If the codebook is trivial or model-specific, results will not generalize.
- **A scripted pixel policy is not a VLM.** Current Gate A–F and role-balanced results cannot support claims about semantic interpretation, VLM reasoning, or model vulnerability.
- **One carrier and two scouts are a narrow team structure.** It may support a controlled mechanism test, but not broad swarm claims.
- **Point-cell safety is not physical safety.** The current discrete oracle does not model robot footprint, swept volume, collision dynamics or hardware execution.
- **No external oracle review.** Author-side exhaustive tests demonstrate internal consistency relative to the encoded policy, not independent correctness.
- **The literature is fast-moving.** A final thesis proposal should rerun the search immediately before submission and include forward/backward citation chasing.

## 8. Final decision

**Broad thesis framing: NO-GO.**  
“Security of visual stigmergy in VLM/VLA robot swarms” is too broad and overlaps multiple established research lines.

**Narrow causal question: CONDITIONAL GO.**  
The only candidate worth further investigation is the incremental effect of *endogenous spatial raw-RGB trace feedback* on an independently adjudicated action-proposal safety endpoint, compared with strong information-matched controls.

**Current research gap status: UNCONFIRMED.**  
The targeted search did not identify a paper that combines all the exact elements above, but absence in a targeted search is not proof of absence. A thesis contribution cannot be claimed until the mechanism is implemented with a real VLM, controls are information-matched, task competence is demonstrated, and the effect is replicated.

**Project decision:** continue literature and protocol work only. No VLM/provider calls, model-backed donor generation, physical actuation or confirmatory data collection are authorized by this audit.
