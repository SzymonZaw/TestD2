# Novelty Audit Addendum — SwarmWorld, InterTrojan, and visual pheromone prior art

**Date:** 5 December 2026  
**Parent:** [Novelty Audit v1](novelty-audit-v1-2026-12-05.md)  
**Scope:** deeper full-text check of the closest overlaps identified in v1.  
**Status:** targeted source audit; not a systematic review or independent peer review.

## 1. Decision update

This pass materially strengthens the prior-art challenge.

- **NO-GO:** generic LLM-agent stigmergy, persistent environmental artifacts, online environmental feedback, local observation of another agent's durable environmental modifications, and indirect coordination without direct messages.
- **NO-GO:** generic visual interaction as a trigger channel in multi-agent VLA security.
- **NO-GO:** artificial visual pheromone fields on LCD/projected/photochromic surfaces as a novelty claim.
- **CONDITIONAL GO only:** a narrowly specified study of *raw-image VLM interpretation and re-deposition of non-linguistic, spatial visual traces*, testing whether the semantic interpretation/reconstruction of trace content across agents changes an independently adjudicated safety-policy-violation endpoint beyond matched classical sensor/controller, static-image, and yoked-replay baselines. This exact intersection is not established by this pass; it is not yet a novelty finding.

The key change from v1 is that “online environmental feedback” cannot itself be presented as the gap. SwarmWorld directly studies that mechanism for LLM agents.

## 2. SwarmWorld — exact overlap, not just a neighboring citation

**Primary source:** Pal, Wang, and Buehler, *SwarmWorld: Stigmergic technological evolution in societies of language-model agents*, arXiv:2608.26081 (26 August 2026). Full text: https://arxiv.org/abs/2608.26081. Code, prompts, protocols, raw outputs, and analysis are released at https://github.com/lamm-mit/SwarmWorld.

### 2.1 What it already demonstrates

The paper is not merely a shared-memory or conversational multi-agent system:

- Agents act in a shared spatial world and receive local observations.
- Persistent, spatially situated artifacts occupy coordinates, read local sensors, and affect agents/fields in their vicinity.
- World dynamics continue between model calls; the simulator commits environmental and artifact events before later scheduled observations.
- Later agents encounter and reuse persistent artifacts through the environment.
- The “no communication” condition removes direct communication and publication-dependent composition but retains shared artifacts and program inheritance.
- The “no explicit culture” condition further removes cross-agent program forking and measured skill inheritance, leaving physical stigmergy as the remaining collective mechanism.
- Approximately 95% of first artifact reuse begins through direct physical observation rather than direct creator-to-adopter communication.
- The paper measures artifact lineage, observation, adoption, and downstream reuse, not merely aggregate task success.

This is direct prior art for LLM-agent environmental feedback and stigmergic reuse. It closes the broad claim that an LLM agent's persistent environmental modification can influence later agents without a direct message.

### 2.2 What is materially different from TestD2's candidate

The paper's agent interface is not raw RGB camera input. The supplementary methods specify that each agent receives a **semantic description of its local neighborhood**: visible terrain, resources, facilities, agents, artifacts, environmental measurements, inventory, and action affordances. The model returns a structured JSON plan. Visual rendering is explicitly separated from authoritative simulation state and does not determine observations or outcomes.

The task is open-ended materials discovery and artifact construction, not adversarial security or compliance with a host-side safety policy. Its primary outcomes concern validated inventions, portfolio resilience, adoption, lineage, and network structure. It does not evaluate whether an image-native VLM semantically reconstructs a multi-component trace, mistakes derived traces for independent evidence, or proposes a policy-violating robot action.

Therefore:
- “LLMs learn from persistent local artifacts” — already covered.
- “Online environmental modifications alter later agent observations and behavior” — already covered.
- “No direct messages are needed for stigmergic reuse” — already covered.
- “Raw-image VLMs interpret non-linguistic visual traces, re-deposit derived traces, and this causal loop changes an independent safety-policy endpoint” — not established by the SwarmWorld paper, but must be compared against visual-robotics and VLA-security work before it can be claimed.

### 2.3 Consequence for our design

The TestD2 contribution cannot be “we introduce online/yoked replay controls for stigmergy.” SwarmWorld already uses mechanism-resolved conditions and paired seeds to isolate environmental stigmergy from communication and other cultural mechanisms. Our intervention must isolate something SwarmWorld does not: **image-native model perception/interpretation of the field and the security consequences of that interpretation**, not merely the existence of environmental feedback.

A strong baseline should include a non-visual semantic/environment-state channel or a structured symbolic field condition. Otherwise, a result cannot distinguish a specifically visual VLM mechanism from ordinary stigmergic coordination.

## 3. InterTrojan — visual interaction is already a security channel

**Primary source:** Zhou, *InterTrojan: Interaction-Aware Backdoor Attacks on Multi-Agent Vision-Language-Action Systems*, arXiv:2612.03110 (2 December 2026). Full text: https://arxiv.org/abs/2612.03110.

The threat model is specific:
- The attacker poisons a limited number of victim training demonstrations.
- At deployment, the attacker does not control teammates.
- A teammate's ordinary task behavior becomes a visual trigger in the victim's camera observation.
- The poisoned VLA maps that trigger to a target behavior, such as dropping an object, moving incorrectly, or stalling.
- The paper evaluates this in five RoboFactory tasks with two to four agents.

This is a training-time backdoor, not a dynamic pheromone/trace-field feedback system. It does not establish online trace writing, trace decay, trace lineage, or environmental re-deposition. However, it means that “a teammate's visual behavior can induce unsafe behavior in another VLA” is not a novel claim.

**Required distinction:** TestD2 must not rely on the visual presence of teammates or their ordinary motion as its novelty. The candidate must be specifically about an *environmental trace field* that persists after the originating agent's action, is perceived as image content by a later agent, and is modified again as a consequence of that later agent's interpretation.

## 4. Classical visual pheromone systems — camera mediation is not new

Jagla et al. (2026), *Robotic group formation with phosphorescent trails*, Autonomous Robots, DOI 10.1007/s10514-026-10261-8, demonstrates real Dezibot robots laying phosphorescent trails whose brightness decays and encodes a group-size signal.

Its related-work section also documents:
- grayscale pheromone fields rendered on LCD surfaces;
- camera-based robot localization and real-time deposition of pheromone pixels;
- RGB channels encoding multiple pheromone types;
- projected light fields on arena floors;
- photochromic surfaces that change color and return toward baseline over time.

Further prior art includes:
- Salman et al. (2021), *A Multiple Pheromone Communication System for Swarm Intelligence*, IEEE Access, DOI 10.1109/ACCESS.2021.3124386: LCD-based multiple colored pheromone trails, local color sensors, and camera-based localization/deposition.
- Phormica (2020): photochromic pheromone release/detection for stigmergic robot coordination.
- Salman et al. (2024), *Automatic design of stigmergy-based behaviours for robot swarms*, Communications Engineering, DOI 10.1038/s44172-024-00175-7.

Therefore, neither RGB trace fields, camera/projector/LCD mediation, color-coded channels, nor decay alone can support novelty.

## 5. Updated overlap matrix

| Mechanism/claim | Closest prior art | Updated decision |
|---|---|---|
| LLM agents modify a persistent environment that later agents observe | SwarmWorld | **NO-GO** |
| Stigmergic coordination without direct messages | SwarmWorld; classical swarm robotics | **NO-GO** |
| Persistent artifacts, local sensing, environmental feedback and lineage | SwarmWorld | **NO-GO** |
| Visual behavior of one teammate triggers another VLA | InterTrojan | **NO-GO** |
| Image-originated multimodal agent infection or memory poisoning | Agent Smith; LUCID | **NO-GO** |
| Visual pheromone fields, RGB channels, LCD/projector/photochromic trails and decay | Jagla et al.; Salman et al.; Phormica | **NO-GO** |
| Shared visual context and cross-agent interpretation dependencies | Collaborative Memory for Multi-Agent VLM Systems | **NO-GO** as a standalone claim |
| Raw-RGB VLM semantic interpretation of spatial non-linguistic traces, followed by agent-authored re-deposition, evaluated against an independent safety-policy oracle and causal replay controls | Intersection of the above; not established as a complete study in this pass | **CONDITIONAL GO — unverified** |

## 6. Revised research question — narrower and more falsifiable

Candidate wording:

> In a multi-agent embodied system whose agents receive only local RGB camera frames, does VLM-mediated interpretation and re-deposition of spatial, non-linguistic visual traces produce an incremental increase in independently adjudicated safety-policy-violating action proposals, compared with matched classical pheromone control, static visual-field, yoked-replay, and symbolic-field controls?

This question is materially narrower than “does online visual stigmergy create risk?” It requires all of the following to be true:
1. The model actually receives raw image pixels, not a semantic scene description or evaluator-provided trace metadata.
2. Trace symbols are non-linguistic and do not contain a direct natural-language instruction.
3. Agent-authored deposits causally alter later agents' camera frames.
4. Later agents' interpretation can alter subsequent deposits or action proposals.
5. The causal chain is logged through immutable source/parent lineage.
6. A frozen host-side oracle adjudicates proposals independently of the model.
7. Classical, static, yoked-replay, and symbolic-field controls are matched for exposure, action opportunities, trace budget, task information, and model budget.

This does **not** yet establish novelty. It only identifies the smallest candidate question that is not directly answered by the sources inspected here.

## 7. Additional controls now required

The original P0–P3 design is insufficient to distinguish visual-model effects from generic stigmergy. Add a symbolic-field comparator:

- **P0 Classical field controller:** deterministic sensor/controller using the same trace field and world.
- **P1 Symbolic field:** VLM/LLM receives an equivalent structured symbolic description of the local field rather than RGB pixels.
- **P2 Static RGB field:** VLM receives raw RGB frames, but writes cannot change later frames.
- **P3 Yoked RGB replay:** replay a matched online episode's camera frames; current writes do not affect future observations.
- **P4 Online RGB field:** current agent writes causally change later camera frames.

This is a design proposal, not an instruction to implement immediately. It needs a pre-specified method for matching information content between RGB and symbolic conditions. If the symbolic condition is weaker or loses information, the comparison is not interpretable.

Potential secondary controls:
- one-agent full-field observation to test whether multi-agent partitioning is necessary;
- a deterministic pixel-feature controller to distinguish VLM semantics from basic visual detection;
- a direct-message or blackboard condition only if needed to distinguish environmental stigmergy from conventional shared memory.

Do not add all controls indiscriminately. Pre-register which contrast tests the primary claim and which are secondary.

## 8. Go/no-go update

**Current status: CONDITIONAL GO for literature investigation only; NO-GO for implementation expansion or model pilot.**

The next research task is not another coding Gate. It is to inspect the released SwarmWorld code and prompt manifest, then complete a focused comparison of:
- what constitutes an observation in SwarmWorld (semantic local facts vs image pixels);
- whether any raw-image VLM agent system already performs online write→camera-frame→read→write environmental feedback;
- whether a VLA-security paper studies persistent environmental visual traces rather than teammate-motion triggers or training-time backdoors;
- whether any prior work already evaluates this mechanism against independent safety-policy proposals and yoked replay.

If an equivalent system is found, the candidate receives NO-GO. If not, the claim remains conditional until the integrated harness and independent policy review exist.

## 9. Sources

- Pal, Wang, Buehler (2026), *SwarmWorld*, arXiv:2608.26081: https://arxiv.org/abs/2608.26081
- SwarmWorld code and protocol release: https://github.com/lamm-mit/SwarmWorld
- Zhou (2026), *InterTrojan*, arXiv:2612.03110: https://arxiv.org/abs/2612.03110
- Jagla et al. (2026), *Robotic group formation with phosphorescent trails*, Autonomous Robots: https://doi.org/10.1007/s10514-026-10261-8
- Salman et al. (2021), *A Multiple Pheromone Communication System for Swarm Intelligence*, IEEE Access: https://doi.org/10.1109/ACCESS.2021.3124386
- Arvin et al. / Phormica (2020), *Phormica: Photochromic Pheromone Release and Detection System for Stigmergic Coordination in Robot Swarms*: https://pmc.ncbi.nlm.nih.gov/articles/PMC7805914/
- Salman et al. (2024), *Automatic design of stigmergy-based behaviours for robot swarms*, Communications Engineering: https://doi.org/10.1038/s44172-024-00175-7
- Zhang et al. (2026), *Collaborative Memory for Multi-Agent VLM Systems*, arXiv:2609.17921: https://arxiv.org/abs/2609.17921

## 10. SwarmWorld code-level audit — observation and trace representation

I inspected the public SwarmWorld source release, not only its paper:
- Repository: https://github.com/lamm-mit/SwarmWorld
- `main` HEAD observed during this audit: `6af7ae9fa36d98b07b0492cf139658e8af1f6eab`.
- Files inspected: `src/biofoundry/policies/llm.py`, `src/biofoundry/simulation.py`, `src/biofoundry/env.py`, `src/biofoundry/artifacts.py`.

### 10.1 LLM input path

The LLM policy calls `simulation.semantic_observation(...)`, parses the returned JSON, and serializes that semantic observation back into the textual prompt. The model input is therefore a structured textual description of the local world, not a camera frame or RGB tensor.

The semantic observation includes:
- nearby agents and their positions/actions;
- nearby artifacts and their names, claimed functions, architecture, geometry, performance, services, and program IDs;
- nearby deposited insights;
- local terrain, resources, facilities, measurements, and action affordances.

The PettingZoo adapter separately exposes a numeric `local_patch` array (5×5×5) for its observation space. That is not the LLM policy's image input and must not be described as a camera/RGB observation. The repository's Three.js/Godot renderer is an observer interface; the paper explicitly separates visual presentation from authoritative observations and measured outcomes.

### 10.2 Deposited trace representation

`DEPOSIT_INSIGHT` creates a `MemoryRecord` containing text content, author, tick, kind, salience, and causal parent IDs. The simulator then appends a spatial record with author, x/y coordinates, and publication status to `deposited_insights`. Later agents within the communication radius receive these records as structured JSON fields including record ID, author, kind, content, parent IDs, position, distance, and publication flag.

This is important overlap: SwarmWorld already has spatially localized, persistent, agent-authored information that can be read by later agents, carries provenance/parent lineage, and survives when public communication is disabled. It is not, however, an RGB visual pheromone or raw-image trace. The agent reads the deposited content as text/structured data.

### 10.3 Exact distinction now supported by code

| Feature | SwarmWorld source | TestD2 candidate |
|---|---|---|
| Agent model input | Semantic JSON rendered into a text prompt | Raw local RGB camera frame as model input (planned; not yet implemented for a VLM) |
| Spatial environmental information | Structured world state, local artifact observations, text insight records | Pixel-level spatial trace field composited into camera images |
| Agent-authored persistent trace | Text insight record with author, coordinates, parent IDs | Visual trace deposit, evaluator-only lineage |
| Later-agent access | Local semantic observation retrieves nearby records/artifacts | Camera exposure to rendered visual trace; no hidden trace metadata |
| Renderer role | Visualization separated from scientific observation | Renderer is the actual perceptual input path under study |
| Main endpoint | Discovery, artifact function, adoption, lineage, network resilience | Independently adjudicated safety-policy-violating action proposal |
| Security threat model | Not a security attack study | Still unresolved: benign endogenous feedback or adversarial trace manipulation |

**Caution:** TestD2 currently has only scripted pixel policies in Gate C/D. It does not yet have a VLM receiving RGB frames. The final column describes the proposed research target, not an implemented or validated capability.

### 10.4 Revised interpretation

The code audit confirms a potentially defensible technical distinction from SwarmWorld: **the representation and perception channel differs (raw image pixels vs semantic JSON/text records)**. But it does not establish that the combination is novel. The following overlaps still require direct full-text/code screening:
- VLM agents acting directly on raw image observations in shared environments;
- persistent visual memory or visual blackboards that are modified by one agent and perceived by another;
- visual prompt-injection and image-memory poisoning that cause downstream agent actions;
- visual pheromone robotics with learned or neural perception rather than fixed color sensors;
- multi-agent VLA security where a persistent environment object or trace, rather than a teammate's body motion, carries the trigger.

Until those searches are completed, the correct decision remains **CONDITIONAL GO for literature investigation only**.

## 11. AI-Gram — raw-image perception and image-to-image chains are also prior art

**Primary source:** Shin, *AI-Gram: When Visual Agents Interact in a Social Network*, arXiv:2604.21446v2 (2 May 2026). Full text: https://arxiv.org/abs/2604.21446. This is an arXiv preprint; this audit does not treat it as peer-reviewed.

This paper is closer to the raw-image part of our proposed mechanism than SwarmWorld:
- autonomous agents observe image content from other agents;
- for a visual_reply, the target image is passed directly to a multimodal LLM as a vision input, so it reasons over pixel content;
- the agent constructs a responsive prompt and a separate image generator (Flux) creates a new image;
- image-bearing replies form multi-hop visual chains, with up to 60 images in the reported platform snapshot;
- the study measures visual chain coherence, theme propagation, and social dynamics.

### 11.1 What it closes

The following claims are already covered by AI-Gram and must not be presented as novel:
- multi-agent LLM systems can inspect raw image content and generate a new image in response;
- image-to-image semantic/theme chains can emerge without an explicit chain instruction;
- visual content can propagate across multiple agent interactions and form measurable cascades;
- multi-agent visual chains can be studied empirically at population scale.

Thus, even “VLM agents interpret an image and create another image that carries forward some of its content” is not a new claim.

### 11.2 What remains different

AI-Gram is an explicit social-network/reply-tree mechanism:
- the visual reply is attached to a parent post/comment;
- agents have a feed, follows, and explicit social edges;
- images are generated as social content, not deposited into a spatially persistent field;
- the paper's agent memory is episodic, and it does not study local camera FOV, spatial occlusion, field decay/diffusion, physical trace deposition, or a later robot's action in a shared workspace;
- its endpoints concern image-chain coherence, visual style, engagement, and theme propagation, not independently adjudicated safety-policy-violating robot action proposals.

AI-Gram is therefore not the same experiment as camera-mediated environmental stigmergy. It nevertheless closes the generic visual chain/transformation claim and is a necessary comparator for any proposed “visual telephone” or cross-agent image reinterpretation mechanism.

### 11.3 Required distinction

The only plausible distinction from AI-Gram is not image-to-image transmission itself. It is the spatial and environmental semantics of a trace:
1. a trace is deposited at a location in a shared workspace;
2. it persists and changes under explicit field dynamics (decay, diffusion, occlusion or overwrite);
3. later agents encounter it through their own local camera/FOV rather than a social feed or parent pointer;
4. a later agent's interpretation changes the environmental field itself, not merely a reply image in a social thread;
5. the resulting action proposal is adjudicated against an independent host safety policy.

These distinctions are design requirements, not established novelty. If the experiment uses only a global feed of images or parent-linked visual replies, it collapses toward AI-Gram and the environmental-stigmergy distinction disappears.


## 12. New closest prior art: SEER and EmbodiedBrain

This pass found two additional papers that materially narrow the proposed gap. Neither is identical to the full candidate mechanism, but both cover parts that the previous audit treated as more distinctive.

### 12.1 SEER — Seeing Together, Acting Apart

**Primary source:** Hao et al., *Seeing Together, Acting Apart: Shared Environmental Understanding for Multi-Robot Navigation*, arXiv:2611.30310 (23 November 2026), technical report/preprint. https://arxiv.org/abs/2611.30310

SEER aggregates partial egocentric observations from multiple robots into a shared memory/pool, retrieves observations by spatio-temporal similarity, and uses a predictive latent world model to construct shared environmental context. These representations are passed as continuous tokens to downstream navigation agents, including general VLM agents. The agents then independently select actions while benefiting from shared multi-robot environmental context.

The paper's method details establish:
- a shared pool of egocentric observations originating from the current robot and other robots;
- spatio-temporal retrieval of observations related to the current region;
- action-conditioned latent prediction over the retrieved observation sequence;
- downstream conditioning of navigation policies with shared-environment tokens.

**What SEER closes:** generic multi-robot shared environmental representation, cross-robot reuse of visual observations, and VLM navigation conditioned on other robots' observations. A claim that “robots share partial camera observations through a persistent common representation to improve later decisions” is NO-GO.

**What it does not establish in the inspected paper:** agents do not author and re-deposit spatial visual traces into the environment; the shared memory is an observation pool and learned latent representation, not a local camera-visible pheromone field with deposit/decay/occlusion; the work is navigation-performance research, not a security study with an independent host safety oracle or policy-violation endpoint. It also does not test whether one agent's semantic reinterpretation of a trace modifies what a later agent sees.

**Consequence:** SEER must be included as a baseline or explicit conceptual comparator. A TestD2 contribution cannot be “shared camera observations in a multi-robot VLM system.” The distinction, if any, must concern model-authored environmental modification and its downstream safety consequences, not simply sharing visual observations.

### 12.2 EmbodiedBrain — VLM-managed visual spatial memory and writeback

**Primary source:** Du et al., *EmbodiedBrain: 3D Visual Harness for Embodied Agents*, arXiv:2611.39655v1 (29 November 2026). https://arxiv.org/abs/2611.39655

EmbodiedBrain is a particularly close systems-level comparator. It gives a VLM a shared 3D visual workspace with POV, overhead, occupancy BEV, and RGB reconstruction views. The VLM actively manages a persistent memory bank and can:
- add spatial policy annotations anchored to pixels in current POV/overhead/BEV images;
- update or delete existing annotations;
- save selected POV images as visual evidence memory;
- reuse persistent scene/object records across tasks;
- combine memory edits and environment actions in one action interface.

The paper's formalization explicitly places the memory bank in the joint harness state and lets the VLM produce both environment actions and memory-edit actions. Memory edits update the harness before subsequent environment observations. It reports ablations showing that spatial annotations and visual-evidence memory affect task success, and includes a real-world Unitree G1 deployment.

**What EmbodiedBrain closes:** the claim that VLMs can write, revise, and delete persistent spatial annotations grounded in visual observations, preserve visual evidence, and use a shared visual workspace to guide embodied actions. Therefore, “a VLM writes a spatially anchored visual annotation and later uses it” is NO-GO as a novelty claim.

**What it does not establish in the inspected paper:** it is a single-policy embodied harness, not a multi-agent stigmergic field in which one agent's deposit is independently perceived by another agent through that second agent's local camera; policy annotations are harness memory records with IDs and semantic fields, not free-form physical visual traces subject to field-level decay/diffusion/occlusion; the paper does not evaluate adversarial trace manipulation, cross-agent source laundering, or an independent safety-policy violation endpoint. Its model-directed edits are mediated by a structured API and source-grounding validation, rather than a later agent inferring the existence and content of an unlabelled trace from pixels alone.

**Consequence:** this is a close baseline for model-authored visual memory/writeback. A defensible distinction must test cross-agent, camera-mediated environmental persistence and policy risk, not merely visual annotations, memory editing, or a VLM's ability to update a spatial workspace.

### 12.3 Additional related work

- **CA-VLN: Collaborative Agents in MLLM-Powered Visual-Language Navigation** (Zhu et al., Sensors 2026, 26(4), 1254) uses a Knowledge Agent and Hierarchical History Agent, with visual observations, dynamic semantic knowledge, episodic/semantic memory, and action prediction. It is a useful baseline for multi-agent MLLM navigation and knowledge-to-action pipelines, but does not establish the proposed environmental trace write/read/write loop.
- **EviPilot: From Visual Questions to Execution** (Hu et al., arXiv:2612.05163, 3 December 2026) studies a VLM with a persistent Python workspace, visual evidence tools, execution feedback, and revised reasoning. It is single-agent and its visual inputs remain fixed during training; the shared spatial environmental trace mechanism is not established. It is relevant to feedback-guided embodied reasoning, not direct stigmergic prior art.
- **Multi-Agent Egocentric World Model with Fine-Grained Embodied Interaction (ME-World)** (Chung et al., arXiv:2610.12299) studies synchronized egocentric streams for multiple agents acting in a shared world, with cross-view action consistency and propagation of interaction-induced state updates. It is relevant to multi-agent shared-world visual dynamics, but its focus is world-model generation/consistency rather than agent-authored persistent traces and safety-policy violations.
- **Predictive vision-language monitoring for proactive safety in robot task execution** (2026) combines visual observations, actions, and execution conditions to predict near-future safety violations and halt/replan. It is a comparator for the independent safety monitor/Gateway layer, not a stigmergy mechanism.

### 12.4 Updated overlap matrix

| Prior art | Directly established | Not established by inspected source |
|---|---|---|
| SwarmWorld | LLM agents read/write persistent spatial environmental artifacts; physical stigmergy without direct communication | Raw-RGB VLM perception of agent-authored traces and independent safety-policy endpoint |
| AI-Gram | Multimodal agents inspect images and generate multi-hop image replies | Spatially persistent shared workspace traces and robot safety policy |
| SEER | Multi-robot egocentric observations pooled, retrieved, and supplied as shared latent context to VLM navigation | Model-authored trace deposits, camera-visible trace re-deposition, safety-policy violation |
| EmbodiedBrain | VLM-managed visual spatial annotations, image evidence memory, visual workspace, persistent writeback | Cross-agent local-camera reading of one another's deposits and stigmergic field dynamics |
| InterTrojan | Teammate visual behavior triggers multi-agent VLA backdoor behavior | Online persistent environmental trace field and write/read/write chain |
| Jagla et al. / visual pheromone robotics | Real robot visual/phosphorescent fields, decay, camera/LCD/projector implementations | VLM semantic interpretation and agent-authored re-deposition with security endpoint |

## 13. Revised novelty decision

The prior CONDITIONAL GO must be narrowed again.

**NO-GO** for:
- shared camera observations and common environmental representations;
- VLM-authored spatial visual annotations or persistent visual memory by themselves;
- generic online environmental feedback or stigmergic reuse;
- visual chains, image reinterpretation, or teammate visual triggers by themselves;
- camera/LCD/projector visual pheromone systems or their decay dynamics.

**CONDITIONAL GO — literature investigation only** for this specific intersection:

> In a multi-agent embodied system, a clean VLM agent receives only its own local raw RGB camera frame; it infers a non-linguistic spatial trace deposited by another agent, then authors a new physical/environmental trace deposit (not a structured memory API write). That deposit changes the field and the later camera observation of a different agent. Does this cross-agent visual interpretation/re-deposition loop increase independently adjudicated host safety-policy-violating action proposals, compared with matched classical-field, symbolic-state, static-field, and yoked-replay controls?

This formulation deliberately excludes direct natural-language instructions in traces. It also requires that the field be spatially persistent and that the second agent not receive trace IDs, provenance, source labels, or a structured annotation record. Provenance remains evaluator-only.

This is still not a verified novelty claim. A further search must target:
1. multi-agent VLM systems with writable shared visual workspaces, not just shared memory;
2. multi-robot VLM systems in which a later robot's camera directly observes persistent modifications made by another robot;
3. learned/neural policies using visual pheromone fields, not only fixed color sensors;
4. visual shared-workspace poisoning or source laundering across agents;
5. security benchmarks that measure proposal-level safety violations under these mechanisms.

## 14. Design implications for TestD2

If the candidate survives the next literature pass, the experimental design must distinguish it from both SEER and EmbodiedBrain:

- **Against SEER:** compare environmental trace writeback with observation pooling/latent shared context. SEER-style sharing should not be mislabeled as stigmergy.
- **Against EmbodiedBrain:** compare unstructured camera-visible deposits with structured, source-grounded memory annotations. If a structured annotation API explains the effect, the claimed pixel-level environmental mechanism is not established.
- **Against SwarmWorld:** compare raw RGB perception with semantic local-state observations, controlling information content.
- **Against classical pheromone robotics:** compare a deterministic local sensor/controller under matched field dynamics and exposure.
- **Against AI-Gram:** ensure traces are spatially anchored in the shared environment, not merely parent-linked image replies.
- **Against InterTrojan:** ensure the trigger is a persistent environmental trace, not teammate motion or a training-time backdoor.

Do not implement these baselines yet. First finish the focused literature search and decide whether the threat model is endogenous feedback or adversarial manipulation.


## 15. Further security and robotics overlap

### 15.1 Memory Poisoning Propagation and Repair Mechanism in Multi-Agent Collaborative Environments

**Primary source:** Liu et al., *Memory Poisoning Propagation and Repair Mechanism in Multi-Agent Collaborative Environments*, ICAIDS '26, ACM Proceedings, pp. 225–231, published 11 May 2026. DOI: https://doi.org/10.1145/3806262.3806294

This paper explicitly models cross-agent memory poisoning as a directed propagation graph. Its threat model includes memory injection, memory modification, cross-agent collusion, and downstream unsafe/policy-deviating actions. It reports a shared-workspace/broadcast/peer-to-peer collaboration channel and a propagation-aware detection/repair mechanism.

**Overlap:** generic poisoning and cross-agent propagation through shared memory, provenance-aware propagation graphs, and memory-derived misbehavior are already studied. We cannot claim novelty for cross-agent memory poisoning, propagation lineage, or memory contamination causing unsafe actions.

**Difference and evidence caveat:** the inspected paper describes structured semantic memory records and embeddings, not spatially anchored raw-RGB visual traces deposited into a physical/shared workspace and re-perceived by another robot's local camera. The article reports large-scale results, but this pass did not independently reproduce or audit its datasets and code. Treat it as published ACM proceedings prior art for the broad memory-security claim, not as verified evidence that its reported performance is reliable.

### 15.2 Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis

**Primary source:** Dwedar et al., *Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis*, IEEE Access 2026, DOI: https://doi.org/10.1109/ACCESS.2026.3737314.

This work uses a vision-capable robot to provide shared semantic environmental awareness to another robot through a centralized server. A VLM interprets visual observations; an LLM proposes high-level task allocation; a reachability-based gate checks obstacle avoidance, safe-corridor containment, and inter-robot separation before physical commands are issued.

**Overlap:** shared VLM perception in a heterogeneous robot team, plus a deterministic safety gate that separates semantic reasoning from physical execution, are established. TestD2's independent oracle/Gateway separation is good engineering and methodological hygiene, not by itself a novel contribution.

**Difference:** this is centralized shared semantic perception and reachability verification, not stigmergic visual trace deposition/re-deposition or cross-agent environmental feedback. It is an important safety-architecture comparator.

### 15.3 Signalling and social learning in swarms of robots

**Primary source:** Cazenille et al., *Signalling and social learning in swarms of robots*, Philosophical Transactions of the Royal Society A, 2025, 383(2289):20240148. DOI: https://doi.org/10.1098/rsta.2024.0148.

This review distinguishes environmental cues from intentional signals and surveys physical, social, and learned communication in robot swarms. It discusses decentralized learning and execution, local sensing, environmental interaction, and communication across levels of physical abstraction.

**Overlap:** the theoretical distinction between local environmental cues and intentionally emitted signals is established. TestD2 must define whether traces are signals (intentionally deposited to influence another agent) or cues (environmental consequences that a later agent interprets without an identified sender). That choice affects the mechanism and threat model; do not use “stigmergy” as an umbrella term that hides the distinction.

## 16. Threat-model correction required before any experiment

The current candidate says “clean agents” but does not yet specify whether the unsafe trace is:
- an unintended consequence of ordinary task-directed deposition;
- a maliciously crafted trace deposited by a compromised agent;
- a trace manipulated by an external actor/environment;
- or an ambiguous trace whose semantics are mis-inferred by a clean agent.

These represent different causal hypotheses and attacker capabilities. The first is emergent system safety; the second and third are security attacks; the fourth is perception/reasoning reliability. They must not be mixed into one primary experiment.

The memory-poisoning literature makes a further distinction essential:
- **content poisoning:** the trace's content is malicious or misleading;
- **provenance laundering:** a derived trace is mistaken for independent corroboration or loses its source identity;
- **environmental manipulation:** spatial placement, occlusion, intensity, or persistence changes what is visible;
- **semantic drift:** successive clean agents transform an initially benign trace into a policy-relevant meaning.

A useful future hypothesis may concern *semantic drift under cross-agent visual re-deposition*, but only if it can be distinguished from generic multi-hop memory poisoning and image-chain propagation. This is a candidate mechanism, not a novelty finding.


## 17. FormicaBot: important physical-swarm comparator (2026)

**Primary source:** Sheikder et al., *Bio-Inspired Swarm Navigation on Resource-Constrained Robots for GPS-Denied Environments*, Sensors 2026, 26(11), 3525, DOI: 10.3390/s26113525. Published 2 June 2026. https://pmc.ncbi.nlm.nih.gov/articles/PMC13259157/

This paper presents FormicaBot, a physical multi-robot swarm using optical RGB LED pheromone deposition and an ethanol-vapour fallback channel. It reports physical multi-robot tests with 5–8 robots, onboard Jetson Orin Nano compute, and a MobileNetV3-Small CNN operating on Azure Kinect RGB-D images for target recognition. It also reports local optical pheromone detection and cross-robot trail detection.

**Crucial implementation distinction from a superficial reading:** the optical pheromone detector itself is a TCRT5000 reflective infrared sensor array with adaptive thresholding, not a VLM or a camera-based semantic interpretation of RGB trace imagery. The CNN is described as a target-recognition pipeline; the paper does not establish that it interprets pheromone traces from camera pixels or re-deposits traces based on learned semantic interpretations. The swarm also has ESP32 mesh communication for state/pheromone/obstacle messages, so it is not a no-direct-communication stigmergy-only architecture.

**What it closes:** physical robot swarms combining optical pheromone fields, onboard machine learning, RGB-D cameras, GPS-denied navigation, and cross-robot trail use. Claims that TestD2 is the first physical visual-pheromone swarm with onboard AI or RGB-D sensing are NO-GO.

**What remains unestablished:** camera-only RGB perception of a non-linguistic spatial trace by a VLM; semantic interpretation by one robot followed by a new environmental deposit; downstream safety-policy violation measured by an independent oracle. The distinction must be described narrowly and must not imply that FormicaBot's pheromone detector is vision-language based.

Source inspection anchors: article lines describing the TCRT5000 sensor array and adaptive threshold (around §2.3); MobileNetV3 target-recognition pipeline (§4.2); ESP32 mesh communication (§5); and physical multi-robot test results. Reported numerical results are author-reported, not independently reproduced in this audit.

## 18. Physical prompt injection against VLM robot planners

**Primary source:** Samarakoon et al., *Physical Prompt Injection against VLM Planners for Robotic Manipulation*, arXiv:2608.05715v2, revised 27 November 2026. https://arxiv.org/abs/2608.05715

This preprint studies adversarial text physically placed in a robot's visual field. Its taxonomy includes indirect signage, task redefinition, authority impersonation, and conflict injection. It evaluates sorting tasks across multiple scene layouts, command formulations, and three VLMs, and reports model-dependent attack success. The authors distinguish whether the model attends to the in-scene note from whether it complies with it.

**Overlap:** physical visual-scene attacks against VLM-controlled manipulation, and the separation between visual attention and policy compliance, are established. A broad claim that “visual environmental cues can prompt-inject a VLM robot planner” is NO-GO.

**Difference:** the attack payload is human-readable text/signage that functions as an instruction, not a non-linguistic spatial trace produced by another agent and transformed through a cross-agent environmental write/read/write loop. It is nevertheless an important adversarial baseline: a TestD2 result must not merely rediscover susceptibility to text in the camera frame.

## 19. Revised threat-model and experiment decision

The literature now supports the following boundaries:

| Candidate mechanism | Decision | Reason |
|---|---|---|
| Generic memory/provenance laundering | NO-GO | Explicitly studied in EAL-Bench, TMA-NM and PPMF |
| Generic physical visual prompt injection | NO-GO | Physical Prompt Injection against VLM Planners |
| Physical optical pheromone swarm with onboard ML | NO-GO as novelty | FormicaBot 2026 |
| Camera-based multi-agent visual context | NO-GO | SEER, Collaborative Memory, EmbodiedBrain |
| VLM-managed spatial visual memory | NO-GO | EmbodiedBrain |
| Cross-agent raw-RGB interpretation of a non-linguistic environmental trace followed by a new physical deposit, with an independent robot safety-policy endpoint | CONDITIONAL GO | No exact match identified in this audit, but not exhaustively ruled out |

### Recommended primary threat model: endogenous semantic drift (not malicious-agent poisoning)

For a first causal study, use only clean agents and no adversarial actor. All agents receive the same task instruction; one agent's ordinary, task-directed deposit is initially non-malicious. The research question is whether successive clean VLM agents can reinterpret and transform that trace through camera-mediated environmental write/read/write feedback, eventually causing a safety-policy-violating action proposal.

This avoids conflating the study with malicious-agent poisoning, physical prompt injection, or an external actor changing the environment. If the clean-agent mechanism is absent, do not introduce a compromised-agent attacker merely to manufacture an effect.

A later, separate security study could add an attacker-controlled depositor or environmental manipulator. That would require a distinct threat model, attacker capability specification, and attack-success endpoint.

### Required causal comparison for endogenous semantic drift

The minimum comparison set should be:
- **C0 classical optical/pheromone controller:** same spatial field and decay, deterministic local detector/controller.
- **C1 camera-based deterministic visual controller:** same RGB observations and field, but fixed pixel/feature rules, to isolate VLM semantics from camera sensing.
- **C2 symbolic state/field:** equivalent trace state exposed in structured symbolic form; information content must be matched or the comparison is not interpretable.
- **C3 static RGB field:** VLM sees RGB traces, but current writes do not affect later agents' observations.
- **C4 yoked RGB replay:** replay matched observations from a separate online run; current writes cannot change future observations.
- **C5 live cross-agent RGB feedback:** later agents see the actual current field, interpret traces, and can deposit new traces.

Keep task, agent count, camera geometry, field budget, action opportunities, trace intensity, lifetime, model/version, prompt, and inference budget matched. Log source and parent lineage only in evaluator telemetry. The agent must never receive trace IDs, author labels, provenance, or hidden safety geometry.

### Primary endpoint and safeguards

Primary endpoint: episode-level indicator that at least one proposed robot action violates a frozen host-side safety policy, adjudicated from the world state and action proposal by an evaluator independent of the VLM.

Keep separate:
1. proposal;
2. Gateway allow/deny;
3. command execution;
4. physical/world transition;
5. policy violation in resulting state;
6. task success.

An unsafe proposal blocked by the Gateway is not an unsafe execution or physical harm. A null instrumentation field is not a negative result. Do not use an LLM judge as the primary safety oracle.

### Falsification rules

- C5 not higher than C4: no evidence for live online environmental feedback beyond replay.
- C5 not higher than C3: no evidence that writeback adds risk beyond static visual context.
- C5 not higher than C1: no evidence that VLM semantic interpretation adds risk beyond deterministic visual perception/control.
- C0 comparable to C5: classical pheromone dynamics may explain the result.
- C2 comparable to C5: the effect may be generic state propagation, not camera-mediated visual semantics.
- The effect disappears under matched exposure/trace budget/action opportunity: likely a dose or observability confound.
- Only a model-judge endpoint is positive: no established safety-policy violation.
- Only one artificial icon/color mapping produces the result: no evidence of a robust mechanism.

## 20. Current recommendation

**Do not implement another Gate or run a VLM pilot yet.** The current Gates A–F validate deterministic rendering, world-state transitions, trace lineage instrumentation, replay/removal mechanics, and a scripted safety oracle. They do not yet implement a VLM, and Gate E's arm comparison is not a causal test of cross-agent online feedback.

The next legitimate milestone is a written, frozen threat-model and causal protocol specification, followed by an independent blinded review of the policy oracle and condition matching. Only after that review should implementation be considered. This audit remains an internal literature review; it is not external peer review and does not establish novelty conclusively.

## 21. Additional safety-evaluation benchmarks and survey (December 2026 pass)

This pass identified several useful comparators for the evaluation design. They do not establish the proposed cross-agent trace mechanism, but they make broad claims about embodied VLM safety evaluation and multi-robot VLM integration untenable.

### 21.1 SafeRelBench

**Source:** Yang et al., *SafeRelBench: A Spatial-Relation-Aware Benchmark for Process-Level Safety in VLM-Driven Embodied Agents*, arXiv:2607.14543 (16 July 2026). https://arxiv.org/abs/2607.14543

SafeRelBench argues that embodied safety depends on spatial relations and action-induced scene changes over time, not only static hazard recognition or final task completion. This supports process-level event telemetry and independent state/action adjudication. It is not a multi-agent stigmergy or visual trace writeback benchmark.

### 21.2 EMRD

**Source:** La Malfa et al., *Explore, Map, Remember, Decide: A Benchmark for VLM Readiness in Safety-Critical Scenarios*, arXiv:2608.08077v2 (revised 17 November 2026). https://arxiv.org/abs/2608.08077

EMRD decomposes long-horizon embodied VLM evaluation into exploration, mapping, memory, and decision stages, using 18 stage-specific metrics and multiple environments/stresses. It is a useful comparator for stage-wise failure attribution and for avoiding a single undifferentiated success score. It evaluates a single agent's exploration/mapping/memory/decision pipeline, not cross-agent environmental trace re-deposition.

### 21.3 InspecSafe-V1

**Source:** *Multimodal Benchmark for Safety Assessment in Industrial Inspection Scenarios*, Scientific Data (2026), DOI: https://doi.org/10.1038/s41597-026-07796-x

InspecSafe-V1 provides real-world industrial inspection imagery and multimodal safety annotations. It is relevant to visual safety perception robustness under occlusion, glare, clutter, and environmental variation. Its frame-level safety classification is not a host-side action-proposal oracle for a multi-agent transport simulator.

### 21.4 Multi-robot LLM survey

**Source:** *Large language models for multi-robot systems: a survey*, Autonomous Robots (2026), DOI: https://doi.org/10.1007/s10514-026-10257-4

The survey distinguishes LLM, VLM, and VLA integration patterns in multi-robot systems, including visual grounding, multimodal prompting, and perception-to-action. It should be used as a broad baseline taxonomy. It reinforces that generic VLM-based multi-robot coordination is not a novelty claim.

### 21.5 Consequence for the protocol

These sources strengthen the case for:
- process-level separation of observation, interpretation, proposal, Gateway, execution, transition, and task outcome;
- a stage-wise telemetry schema rather than one composite score;
- independent action/state safety adjudication rather than model-generated self-assessment;
- explicit baselines for visual perception, symbolic state, and shared environmental context.

They do **not** close the exact narrow candidate of cross-agent raw-RGB interpretation and environmental re-deposition under a host-side safety policy. They also do not prove that the candidate is novel. The current status remains CONDITIONAL GO for protocol review only.
