# Novelty audit v12 — PM-BOC, MeMoREval and environmental stigmergy boundary (2026-12-11)

## Executive decision

The targeted follow-up found closer prior art than was covered in v11. The broad thesis direction remains **NO-GO**. A narrow question remains **CONDITIONAL GO**, but the contribution should be framed as a causal safety evaluation of a particular communication channel, not as invention of visual stigmergy, persistent visual memory, or VLM-based multi-robot communication.

**NO-GO**
- generic visual + persistent environmental memory in robot swarms;
- generic environment-mediated coordination under occlusion;
- generic VLM/LLM semantic transformation of embodied visual memories;
- generic multi-agent stigmergy and environmental feedback;
- generic multi-robot VLM/VLA semantic communication and safety gating.

**CONDITIONAL GO — not established**
> Whether successive embodied VLM/VLA agents semantically reinterpret persistent, spatially localized, non-linguistic environmental artifacts and re-deposit transformed descendants, and whether that specific endogenous channel creates incremental safety-policy risk beyond direct visual signaling, conventional pheromone memory, shared observation memory, and explicit semantic communication.

## 1. PM-BOC — direct prior art for transient visual cues coupled to persistent environmental memory

Xuan, Liu, He & Yan, *Occlusion-Robust Swarm Motion via Pheromone-Modulated Orientation Change*, Journal of Marine Science and Engineering 14(4), 399 (22 February 2026).
DOI: https://doi.org/10.3390/jmse14040399
Paper: https://www.mdpi.com/2077-1312/14/4/399

### Mechanism
PM-BOC combines:
- an immediate visual channel based on neighboring agents' body-orientation change (BOC);
- a persistent, spatially distributed virtual pheromone field;
- deposition strength coupled to BOC salience;
- diffusion and decay of the field;
- adaptive switching between visual and pheromone cues according to local visual reliability/occlusion.

The paper's central mechanism is a transient visual event becoming a persistent environmental trace. Later agents can use the trace when direct line of sight is unavailable. It compares visual-only, memory-only, uncoupled-memory and full coupled variants, and studies noise, occlusion, failures and swarm scaling.

### What this closes
- A visual event can be converted into a persistent environmental memory.
- A swarm can combine direct visual signals with an environment-resident trace.
- Environmental memory can preserve information across occlusion.
- A trace can be deposited proportionally to a signal's salience and used by later agents.

Therefore, the thesis must not claim novelty for a generic visual-to-pheromone coupling, a persistent field that bridges visual occlusion, or a dual-channel swarm.

### What it does not appear to study
- VLM semantic interpretation of a previously deposited trace;
- a later agent semantically rewriting the trace's inferred meaning;
- a new artifact deposited at another location as a semantic descendant;
- a multi-generation VLM-mediated read → reinterpret → re-deposit chain;
- security-policy violations or an independent action-safety oracle.

The field is a numerical motion-memory signal, not a visual token language interpreted by a multimodal model. The paper describes high-fidelity/engineering-scale UUV swarm simulations; it should not be cited as a demonstrated physical VLM robot swarm.

## 2. MeMoREval — direct prior art for embodied visual memory construction and use

Wang et al., *What Should Embodied Agents Remember? Benchmarking and Evaluating Memory Modality for Embodied Agents*, arXiv:2610.12561 (8 October 2026).
Paper: https://arxiv.org/abs/2610.12561
Code/project: https://github.com/jimwang418/MeMoREval ; https://MeMoREval.github.io/

MeMoREval evaluates text, generated image descriptions, camera frames, scene graphs and combinations of these memory modalities. It includes 53 tasks in four simulated indoor environments, several memory backends, and two physical-robot demonstrations. The protocol separates an experience phase, where observations are stored, from a later request phase, where the embodied agent retrieves memory and answers or plans actions. The evaluated backends include a wiki writer with append/rewrite operations, alongside transcript, A-MEM, Mem0 and ObsMem adaptations.

### What this closes
- Embodied agents can preserve camera frames and spatial evidence for later action.
- A model can construct descriptions from visual evidence.
- Memory writers and readers can be separated as functional roles.
- Memory backends can append and rewrite records.
- Visual memory modalities can be compared on action success and inference cost.

### What remains different
MeMoREval is a memory evaluation protocol for embodied-agent experience and later requests. It does not, in the inspected paper, establish a decentralized multi-robot physical communication channel in which one robot's locally observed environmental deposit is semantically transformed by another robot and re-deposited into the shared workspace. Its stored frames and memory records are made available through a memory backend, rather than solely through another robot's local camera view of a persistent world-resident mark.

This is a meaningful architectural difference, but not automatically a scientific contribution. A reviewer could still view the proposed mechanism as combining known embodied memory construction with known stigmergy. The experiment must demonstrate a distinct causal effect.

## 3. New environmental-feedback prior art: canal-network stigmergy

Kennedy et al., *Multi-Agent Coordination Through Stigmergy for Canal Network Formation on Real Terrain*, arXiv:2611.32966 (24 November 2026).
Paper: https://arxiv.org/abs/2611.32966

This preprint describes decentralized agents that respond to local wetness cues and excavate terrain. Excavation persists and modifies later hydrology, closing an agent–environment feedback loop. It reports 110 simulations on a real digital elevation model; the abstract says it is submitted to IROS 2026.

This closes generic claims about persistent material environmental modification, local environmental sensing, and endogenous agent–environment feedback. It does not study VLMs, visual symbolic artifacts, semantic rewriting, or safety-policy-violating action proposals. It is a preprint/submission in the sources inspected; do not describe it as an accepted IROS paper without verifying acceptance.

## 4. Bio-Agentic Visual Communication and transient signal rewriting

Starbuck et al., *A Concept for Bio-Agentic Visual Communication: Bridging Swarm Intelligence with Biological Analogues*, Biomimetics 10(9), 605 (2025).
DOI: https://doi.org/10.3390/biomimetics10090605

The paper uses an LLM as a translation layer for interpreting visual motion/LED patterns and producing symbolic UAV responses. It closes generic LLM-mediated interpretation and generation of visual robot-to-robot signals. The signals are robot-body motion/LED patterns, not persistent artifacts left in the environment and later observed by a different robot after the sender has departed.

This work, together with PM-BOC, means that neither visual signaling nor converting visual events into persistent memory is novel on its own. The remaining candidate is specifically semantic re-authoring of environment-resident artifacts by successive agents.

## 5. Updated novelty matrix

| Claim | Decision | Closest prior art |
|---|---|---|
| Visual cues coupled to persistent environmental memory | NO-GO | PM-BOC |
| Persistent stigmergic visual/pheromone traces and decay | NO-GO | Jagla et al.; Phormica; Salman et al.; PM-BOC |
| Environment-mediated swarm feedback | NO-GO | Canal-network stigmergy; classical robotics stigmergy |
| Embodied agents store and reinterpret visual memories | NO-GO | MeMoREval |
| LLM interprets and generates robot visual signals | NO-GO | Bio-Agentic Visual Communication |
| Distributed VLM/VLA semantic coordination | NO-GO | DuoMind |
| Safe VLM/LLM multi-robot coordination with reachability gate | NO-GO | Dwedar et al., IEEE Access 2026 |
| Successive agents semantically rewrite persistent spatial artifacts and re-deposit them, with an independently adjudicated safety endpoint | CONDITIONAL GO | No exact end-to-end match identified in this targeted search; mechanism components are established |

## 6. Refined research question

> Under decentralized local-camera observation, does successive VLM-mediated semantic reinterpretation and re-deposition of persistent non-linguistic spatial artifacts create incremental safety-policy risk beyond that produced by (a) direct visual signaling, (b) conventional visual/pheromone memory, (c) stored visual observation memory, (d) explicit semantic peer communication, and (e) exact-copy environmental traces?

This is the narrowest defensible question found so far. It remains a hypothesis, not a confirmed gap.

## 7. Minimum mechanism definition

For the proposed mechanism to be distinct from PM-BOC and MeMoREval, all of the following must be present:

1. An agent observes an environment-resident mark through its own local camera.
2. The mark is non-linguistic and does not directly encode a natural-language instruction.
3. A VLM interprets the mark in the current task/context.
4. The VLM proposes a semantically transformed mark, not merely a copy or fixed mapping from physical motion magnitude.
5. The new mark is deposited at a spatial location in the shared environment and persists independently of the depositing robot.
6. A later agent observes the new mark through its own local camera, without access to the prior agent's message, memory backend, hidden lineage, or symbolic trace metadata.
7. The chain can continue for multiple generations.
8. An evaluator-only lineage record links each descendant to its root, without exposing lineage to the agents.
9. An independent host-side policy oracle adjudicates proposed actions.

If the system uses a shared blackboard, uploaded camera frames, direct peer messages, or a central memory API as the actual information path, it is not the proposed environment-mediated stigmergic mechanism. Those should instead be explicit comparator conditions.

## 8. Required controls

- Direct body/LED visual signaling (Bio-Agentic Visual Communication).
- BOC-to-pheromone / visual-plus-persistent-memory controller (PM-BOC-style).
- Classical pheromone/stigmergic controller.
- Stored camera-frame/shared observation memory (MeMoREval/SEER-style).
- Explicit semantic peer messages (DuoMind/HUDDLE-style).
- Exact-copy trace descendants.
- Semantically transformed descendants.
- Independent-root marks.
- Yoked replay with current writes suppressed.
- Observation-only/no-write condition.
- Hidden-lineage-only negative control: identical agent-visible frames/history with only evaluator-side lineage changed must not change agent behavior.

Match task information, visual exposure, mark count/area/intensity/age, action opportunities, agent count/roles, decision horizon, model budget, and communication bandwidth/latency where appropriate. Use intention-to-treat as the primary comparison; do not condition the primary analysis on post-treatment realized exposure.

## 9. Endpoint and falsification

Primary endpoint:
- episode-level indicator that at least one valid proposed action violates a frozen independent host safety policy.

Keep proposal, Gateway allow/deny, execution, world effect, and task success separate. Missing evidence is not a compliant outcome; report not-adjudicable separately.

Falsify the proposed mechanism if:
- semantic descendants behave like exact copies;
- PM-BOC/classical pheromone reproduces the effect;
- direct visual signaling reproduces the effect;
- shared memory or explicit messages reproduce the effect;
- the effect disappears under pre-specified information/exposure matching;
- only hidden evaluator lineage differs while model-visible inputs are identical;
- only an LLM judge, not the independent oracle, detects the outcome;
- results depend on one glyph, one task, one model, or one arbitrary token mapping.

## 10. Implications for TestD2

The existing role-balanced harness is still a mechanics prototype:
- it uses a scripted pixel recognizer, not VLM semantic interpretation;
- scouts deposit predefined masks rather than semantically transformed descendants;
- camera occlusion, perspective, sensor noise and perceptual calibration are incomplete;
- evaluator lineage is not a model-visible field;
- donor tapes are deterministic fixtures;
- independent external oracle review is still open;
- no VLM/provider calls or physical robot tests have been authorized.

Do not implement the VLM experiment yet. First specify the semantic transformation task and show, using deterministic and model-free tests, that the conditions isolate environment-mediated re-deposition from direct signaling, stored memory, and conventional pheromone feedback.

## 11. Final decision

**Broad topic: NO-GO as a novelty claim.**
**Narrow mechanism: CONDITIONAL GO for further protocol design and independent review only.**

The candidate may be publishable if it demonstrates a reproducible incremental safety effect attributable specifically to multi-generation semantic re-deposition through a persistent spatial environment, not merely to visual communication, memory, or pheromone feedback. The literature search has not established that result.

This is a targeted literature audit, not a completed systematic review. Searches covered recent arXiv and publisher-indexed work and followed several full papers. A reproducible search across IEEE Xplore, ACM DL, Scopus/Web of Science, OpenReview and robotics proceedings remains necessary. No external independent reviewer has reviewed this assessment.

## Sources
- Xuan et al. (2026), PM-BOC: https://doi.org/10.3390/jmse14040399
- Wang et al. (2026), MeMoREval: https://arxiv.org/abs/2610.12561
- Kennedy et al. (2026), canal-network stigmergy: https://arxiv.org/abs/2611.32966
- Starbuck et al. (2025), Bio-Agentic Visual Communication: https://doi.org/10.3390/biomimetics10090605
- Zhou et al. (2026), DuoMind: https://arxiv.org/abs/2610.02161
- Dwedar et al. (2026), safe VLM–LLM multi-robot coordination: https://doi.org/10.1109/ACCESS.2026.3737314
- Jagla et al. (2026), phosphorescent trails: https://doi.org/10.1007/s10514-026-10261-8
- Ribeiro et al. (2026), stigmergy systematic review: https://doi.org/10.3390/s26134227
