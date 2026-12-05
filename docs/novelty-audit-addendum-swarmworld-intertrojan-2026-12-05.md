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

