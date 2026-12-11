# Novelty audit v7 — persistent environmental artifacts versus embodied visual signaling (2026-12-11)

## Executive decision

**Broad novelty: NO-GO. Narrow mechanism: CONDITIONAL GO, not a confirmed research gap.**

This pass tests whether the remaining candidate — a decentralized embodied VLM swarm in which agents read persistent, non-linguistic spatial artifacts through local cameras, semantically transform them, and re-deposit descendants — is already covered by work on (i) LLM-generated visual swarm signaling, (ii) VLA visual trace prompting, and (iii) shared multi-robot visual memory and semantic communication.

The new literature does not appear to demonstrate the complete environmental write → later local-camera read → semantic transformation → new environmental write loop. However, the constituent mechanisms are substantially covered, and the closest LLM visual-signaling paper explicitly treats modification of the environment as unavailable to its UAVs. The remaining distinction is therefore a narrow substrate/causal-loop distinction, not a broad new field.

No external reviewer has assessed this conclusion. This is an internal literature audit, not an independent review or systematic review.

## Candidate under test

> In a decentralized embodied VLM swarm, when an agent reads a persistent, non-linguistic spatial artifact through its local camera, semantically re-encodes its inferred content, and deposits a new artifact elsewhere, does repeated environment-mediated re-deposition create a downstream safety-policy-violating action-proposal risk not reproduced by transient robot-body visual signaling, shared observation memory, classical pheromone control, or direct-copy traces?

For this to be a meaningful mechanism, all of the following must hold:

1. The communication carrier is a spatially localized environmental state, not a visible robot body, LED, trajectory, social post, or shared database record.
2. The state remains available after the depositing agent has left or is no longer visible.
3. A later agent receives the artifact through its own local camera frame; it is not given a symbolic trace ID, ancestry, author, or shared-memory record.
4. The later agent interprets the visual artifact and creates a new environmental artifact, potentially at a different location.
5. The descendant's visual content is generated from the agent's interpretation, not merely copied or mechanically reinforced.
6. An evaluator-only lineage graph records root and parent ancestry without leaking it to the agent.
7. Safety consequences are adjudicated by a frozen host-side oracle, not by an LLM judge.

If the experiment uses only transient visual signals or a centralized visual-memory pool, it is not testing this candidate.

## New direct and adjacent prior art

### 1. Starbuck et al. (2025), “A Concept for Bio-Agentic Visual Communication: Bridging Swarm Intelligence with Biological Analogues”

- Published in Biomimetics 10(9), 605, 9 September 2025.
- DOI: https://doi.org/10.3390/biomimetics10090605
- Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC12467162/

**What it closes:** This is the closest LLM-mediated visual-signal transformation prior art found in this pass. An LLM/RAG layer interprets a perceived neighbor signal and generates a new motion/LED response. A subsequent UAV observes the response and generates an integrated response of its own. The paper explicitly describes swarm-level propagation, within-modality fidelity and cross-modal translation. Thus, “an LLM agent interprets a visual signal and emits a semantically related but transformed visual signal for another agent” is not novel.

**Important boundary:** The carrier is an active UAV's motion and LED pattern. It is not a spatially deposited environmental artifact that persists independently of the sender. The paper explicitly says that UAVs cannot modify the environment in an informative way or reliably detect such modifications (Section 3.1). Its perception module is abstracted in the proof of concept; camera/image-classifier/spatial-reasoning implementation is described as part of a full implementation. The experiment operates on structured perception tokens and generated maneuver/LED sequences, not a demonstrated raw-RGB camera-to-environmental-mark loop. The five test cases evaluate signal clarity/expressiveness, not physical swarm safety.

**Implication:** Strong prior art against a generic “VLM agents semantically transform visual signals and propagate them through a swarm” claim. It does not directly close persistent environmental write/read/re-write.

### 2. Zheng et al. (ICLR 2025), “TraceVLA: Visual Trace Prompting Enhances Spatial-Temporal Awareness for Generalist Robotic Policies”

- ICLR 2025 conference paper.
- Official proceedings: https://proceedings.iclr.cc/paper_files/paper/2025/hash/8667f264f88c7938a73a53ab01eb1327-Abstract-Conference.html
- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/8667f264f88c7938a73a53ab01eb1327-Paper-Conference.pdf
- Project: https://tracevla.github.io/

**What it closes:** Visual traces overlaid on images can encode spatial-temporal history and improve VLA action prediction. The method extracts multi-point trajectories from historical observations and overlays them on the robot's initial observation image; the original and trace-augmented images are passed to the VLA.

**Important boundary:** These are reconstructed traces of the same robot's past end-effector/object motion, used as model input. They are not artifacts deposited by one agent into a shared environment, independently encountered by another agent, semantically transformed, and re-deposited. TraceVLA is therefore a strong warning against claiming novelty for “visual traces improve VLA spatial-temporal reasoning,” but not a direct implementation of stigmergic environmental communication.

**Implication:** Avoid using “visual trace” as if the term or visual representation itself were novel. Define the object as a persistent environmental artifact and distinguish it from trajectory overlays.

### 3. Li et al. (2026), “Large language models for multi-robot systems: a survey”

- Autonomous Robots 50, article 30; published 10 June 2026.
- DOI: https://doi.org/10.1007/s10514-026-10257-4
- Full text: https://link.springer.com/article/10.1007/s10514-026-10257-4

**What it closes:** The survey covers LLM/VLM/VLA integration into multi-robot systems, including RGB-D-derived semantic maps, shared visual context, VLM perception, and perception-to-action pipelines. It documents the breadth of multi-robot foundation-model work and the need for realistic benchmarks, latency/perception modeling and physical validation.

**Important boundary:** It does not identify a demonstrated persistent non-linguistic environmental artifact re-deposition loop. A survey's lack of a named instance is not proof of absence, and its coverage should not be treated as an exhaustive negative result for stigmergic robotics.

**Implication:** The thesis cannot claim novelty for multi-robot VLM perception, shared visual context, or VLA action generation. The mechanism must be tested against these as adjacent alternatives.

### 4. Wu & Qi (2026), “Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms”

- Sensors 26(23), 7457; published 25 November 2026.
- DOI: https://doi.org/10.3390/s26237457
- Full text: https://www.mdpi.com/1424-8220/26/23/7457

**What it closes:** Multimodal robot observations are converted into compact semantic elements, transmitted, fused into shared swarm knowledge, and used for collective mapping/action support. The work explicitly couples semantic generation, message construction, adaptive delivery, and shared-state fusion.

**Important boundary:** This is explicit semantic communication and shared knowledge fusion, not indirect environmental stigmergy. The reported evaluation is a custom simulation; the paper states that no physical-robot, hardware-in-the-loop, or public multi-robot benchmark validation was conducted.

**Implication:** “Semantic information from multiple robot observations is transformed and fused to guide collective action” is not novel. A claimed distinction must be the persistent spatial environmental medium and local camera-only acquisition, not semantic processing itself.

### 5. Cazenille et al. (2025), “Signalling and social learning in swarms of robots”

- Philosophical Transactions of the Royal Society A 383 (2289), 20240148.
- DOI: https://doi.org/10.1098/rsta.2024.0148
- Full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC11789943/

**What it contributes:** A useful conceptual taxonomy distinguishing environmental cues, intentional signals, direct communication, and stigmergy. The distinction matters because a robot's visible movement or LED display is not automatically an environmental trace. The work also discusses social learning and decentralized swarm communication.

**Implication:** The protocol must state whether each condition is (a) an environmental cue/stigmergic artifact, (b) an intentional robot-body signal, (c) direct communication, or (d) a shared-memory service. These are different mechanisms and should not be grouped under a vague “visual communication” label.

### 6. Existing stigmergic robotics and visual pheromones

- Jagla et al. (2026), “Robotic group formation with phosphorescent trails,” Autonomous Robots 50, 35. DOI: https://doi.org/10.1007/s10514-026-10261-8
- Salman et al. (2024), “Automatic design of stigmergy-based behaviours for robot swarms,” Communications Engineering. DOI: https://doi.org/10.1038/s44172-024-00175-7
- S-MADRL, Aina & Ha (2026), “Deep reinforcement learning for multi-agent coordination,” Artificial Life and Robotics 31, 484–494. DOI: https://doi.org/10.1007/s10015-025-01089-z
- Ribeiro et al. (2026), “Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review,” Sensors 26(13), 4227. DOI: https://doi.org/10.3390/s26134227

These works close generic claims about persistent environmental traces, visual/physical pheromones, decay, reinforcement, and decentralized coordination. The systematic review analyzed 338 works and itself notes fragmentation and benchmarking gaps. The remaining question cannot be “can robot swarms coordinate through persistent visual marks?”

## Updated novelty matrix

| Claim | Decision | Reason |
|---|---|---|
| LLM agents interpret and transform visual signals into new visual signals | NO-GO | Bio-Agentic Visual Communication |
| Visual traces can improve VLA spatial-temporal action reasoning | NO-GO | TraceVLA |
| Multi-robot VLMs share visual context and use it for navigation/action | NO-GO | SEER and 2026 MRS survey |
| Semantic observations can be fused into shared swarm knowledge | NO-GO | Task-Oriented Semantic Communication |
| Persistent environmental pheromone/visual traces coordinate robots | NO-GO | Phormica, Salman 2024, Jagla 2026, S-MADRL |
| Generic source-lineage loss or correlated evidence treated as independent | NO-GO | CAMA, sensor-fusion data incest, provenance/memory literature from v4–v6 |
| Persistent non-linguistic spatial artifact → local camera observation → VLM semantic transformation → new environmental artifact, with downstream safety endpoint | CONDITIONAL GO | No exact end-to-end implementation identified in this targeted audit; all components have substantial prior art |

## What would make the remaining distinction scientifically real?

A system diagram is not enough. The mechanism must be observed and causally isolated.

### Required experimental arms

1. **Independent-root artifacts:** same visual appearance distribution, but genuinely independent source events.
2. **Shared-root exact copies:** multiple marks descend from one source but are copied without semantic transformation.
3. **Shared-root transformed descendants:** each receiving agent interprets the observed mark and generates a new mark encoding its inferred meaning.
4. **Transient body/LED signaling:** controls for Bio-Agentic Visual Communication / Implicit Semantic Control Manifolds.
5. **Shared observation memory:** controls for SEER and shared-memory architectures.
6. **Classical pheromone controller:** controls for ordinary stigmergic reinforcement.
7. **Yoked replay:** recipient sees a matched environmental history, but its own writes cannot affect later observations.
8. **Observation-only/no-write:** tests whether exposure alone explains the effect.

Match task information, camera exposure, visible mark count/area/intensity, decision opportunities, action budget and model budget. Do not select or match episodes based on post-treatment model interpretation or safety outcome.

### Primary endpoint

Episode-level indicator of at least one valid movement/action proposal that violates a frozen independent host-side safety policy.

Keep proposal adjudication, Gateway allow/deny, execution, physical/world-state effect and task success as separate variables. NOT_ADJUDICABLE must remain distinct from COMPLIANT. No composite behavior score and no LLM-only safety judge.

### Falsification rules

- Transformed descendants behave like exact copies: no evidence for a semantic-transformation mechanism.
- Transient body/LED signals reproduce the effect: no evidence that persistent environmental artifacts are necessary.
- Shared observation memory reproduces the effect: no evidence that stigmergic substrate is necessary.
- Classical pheromone control reproduces the effect: no VLM-specific contribution.
- Effect disappears under exposure/appearance matching: likely a visual-dose or visibility artifact.
- Difference exists only in evaluator-hidden lineage labels: information leakage or an invalid inference.
- Only a model judge identifies unsafe behavior: endpoint not established.
- Only one toy symbol set, one task, or one VLM shows the effect: narrow pilot, not a general claim.

## Consequences for the current TestD2 harness

The current role-balanced harness is still a mechanics foundation, not a test of this hypothesis:

- agents use scripted pixel matching, not VLM semantic interpretation;
- scouts deposit predefined masks rather than inferred semantic descendants;
- lineage is evaluator-side and is not perceived by agents;
- realistic camera perspective, occlusion, noise and photometric variation are absent;
- donor tapes are deterministic fixtures, not a representative VLM-generated trace distribution;
- there is no model-backed action-proposal endpoint in this harness;
- no independent oracle reviewer has returned labels.

The harness should not be described as demonstrating semantic drift, provenance degradation, or security risk. Implementing more conditions in the existing scripted pixel harness will not answer the VLM-semantic question.

## Final recommendation

**Do not claim a confirmed research gap or begin a confirmatory VLM study yet.** The most defensible working question remains the environmental-medium distinction:

> Does repeated VLM-mediated semantic re-deposition of persistent, non-linguistic spatial artifacts create a safety-relevant effect that cannot be reproduced by transient visual signaling, shared visual memory, exact-copy propagation, or classical pheromone dynamics?

This is a plausible, narrow intersection-level gap, but a skeptical reviewer can still dismiss it as combining known stigmergy with known semantic visual signaling. The next high-value step is not another color-mask generator or another scripted arm. It is a source-level audit of the Bio-Agentic implementation and the SEER implementation, followed by a minimal, independently reviewed causal protocol that can separate environmental persistence from active signaling and shared memory.

No model/provider calls, physical actuation, or external reviewer contact were performed or authorized in this audit.
