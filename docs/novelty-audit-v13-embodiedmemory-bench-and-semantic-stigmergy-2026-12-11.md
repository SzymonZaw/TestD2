# Novelty audit v13 — EmbodiedMemory-Bench and updated boundary of environment-mediated VLM stigmergy (2026-12-11)

## Executive decision

This pass checks whether recent embodied-memory work closes the remaining candidate. It identifies **EmbodiedMemory-Bench (EMem-Bench)** as a major adjacent benchmark that should be treated as mandatory prior art.

**NO-GO**:
- generic embodied visual memory construction, updating and retrieval;
- generic environment-state updates from action outcomes;
- generic persistent pheromone/visual environmental memory;
- generic transient visual signalling coupled to persistent environmental memory;
- generic multi-robot VLM/VLA semantic communication and safety verification.

**CONDITIONAL GO — not confirmed**:
> A decentralized multi-agent communication mechanism in which each recipient has only local camera access to persistent, non-linguistic spatial artifacts in the shared physical environment, uses a VLM to semantically reinterpret an observed artifact, and re-deposits a transformed artifact that becomes the next agent's only access path to that information; the study measures incremental independently adjudicated safety-policy risk relative to established direct-signal, memory, messaging and classical-stigmergy controls.

This is not a claim that visual memory, semantic rewriting, or stigmergy is new. The proposed distinction is the *inter-agent, environment-resident, camera-only causal path* and its security consequence.

## 1. EmbodiedMemory-Bench (EMem-Bench)

Liang et al., *EmbodiedMemory-Bench: Benchmarking Embodied Memory for Long-Horizon Embodied Tasks*, arXiv:2609.28236, 23 September 2026.
Paper: https://arxiv.org/abs/2609.28236
Project: https://zju-omniai.github.io/EmbodiedMemoryBench/

### What it contributes

- 2,554 interactive episodes across four task families: Passive Observation, Dynamic Tracking, Interaction Failure and Experience Generalization.
- Tests memory construction from multimodal interaction history and later use of that memory to perform embodied tasks.
- Introduces Embodied-Memorizer (EMem), with spatial, event and scene memories.
- Memory stores observations, environmental changes, action outcomes and corrections; records can be updated as interaction continues.
- Evaluates 16 open-source and proprietary MLLMs and representative memory systems.
- Reports that models remain weak and uneven across the evaluated memory tasks; EMem improves the measured task success under matched backbones.

### Relevance to this dissertation

EMem-Bench closes broad novelty claims about:
- embodied agents remembering fine-grained visual observations;
- maintaining dynamic spatial state;
- recording action outcomes as reusable memory;
- updating memory as the agent interacts with a changing environment;
- translating accumulated embodied memory into subsequent actions.

It is especially important because its memory loop is not just passive image storage: the model decides what to write, what to retrieve and how to act using retrieved memory.

### Exact boundary

The inspected paper defines an experience-history/memory-backend workflow. It does not describe a decentralized multi-robot communication experiment in which:
1. one robot leaves a persistent non-linguistic artifact at a physical location;
2. another robot sees it only through its own local camera;
3. that second robot semantically rewrites the artifact;
4. the rewritten artifact is deposited elsewhere in the shared world;
5. a third robot receives the information only through that new environmental artifact.

A search of the full arXiv text found no "multi-agent" or "rewrite" terms. EMem updates external spatial/event/scene memory records, which is an important adjacent mechanism but not the same information channel.

This difference is not automatically enough for novelty. A reviewer could reasonably argue that environment-mediated trace rewriting is a stigmergic implementation of embodied memory. The work must show a causal property that cannot be explained by a memory backend or conventional stigmergic field.

## 2. PM-BOC — visual cue coupled to persistent pheromone memory

Xuan et al., *Occlusion-Robust Swarm Motion via Pheromone-Modulated Orientation Change*, Journal of Marine Science and Engineering 14(4), 399, 22 February 2026.
DOI: https://doi.org/10.3390/jmse14040399
Full text: https://www.mdpi.com/2077-1312/14/4/399

PM-BOC combines:
- transient visual body-orientation-change cues from nearby agents;
- a persistent scalar virtual pheromone field;
- deposition proportional to instantaneous turning rate;
- reaction-diffusion and decay;
- adaptive fusion of visual and memory channels based on visible-neighbor density.

It directly closes generic claims about converting a visual event into persistent environmental memory and using that memory to maintain coordination under occlusion. Its pheromone field stores motion history; the field is not a semantic visual token interpreted by a VLM.

The paper reports physics-based and high-fidelity simulation, including a 50-UUV swarm. The inspected article's methods describe simulation and modelled sensing; do not describe it as a physical VLM robot-swarm experiment.

The remaining distinction is not "visual plus pheromone." It is successive VLM semantic reinterpretation and re-deposition of non-linguistic spatial artifacts.

## 3. Other prior art that remains mandatory

### MeMoREval
Wang et al., *What Should Embodied Agents Remember?*, arXiv:2610.12561.
https://arxiv.org/abs/2610.12561

53 embodied-memory tasks, visual frames and scene-graph memory, writer/retrieval protocol and two physical-robot demonstrations. Closes generic embodied visual-memory modality comparisons and memory-writing claims. It is not a decentralized robot-to-robot environmental artifact channel.

### Embodied multi-agent VLM system for digital-twin-assisted assembly
Liu et al., *From insight to action: Embodied multi-agent system integrating vision language model for digital twin-assisted human-robot collaborative assembly*, Journal of Manufacturing Systems 85 (April 2026), 531–556.
DOI: https://doi.org/10.1016/j.jmsy.2026.02.013

Closes broad multi-agent VLM embodied task orchestration, semantic alignment, digital-twin mapping and robot execution in collaborative assembly. Its architecture is not the proposed local-camera-only environmental trace chain.

### DuoMind
Zhou et al., *DuoMind: Enabling Distributed Multi-Robot Coordination with Semantic Communication*, arXiv:2610.02161.
https://arxiv.org/abs/2610.02161

Closes distributed VLM orchestration, VLA execution, semantic peer messaging and long-horizon multi-robot manipulation. Must be an explicit semantic-message comparator.

### Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis
Dwedar et al., IEEE Access 14 (2026), 149288–149310.
DOI: https://doi.org/10.1109/ACCESS.2026.3737314

Closes generic VLM/LLM shared perception, multi-robot task allocation and deterministic reachability-based safety checking.

### Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review
Ribeiro et al., Sensors 2026, 26(13), 4227.
DOI: https://doi.org/10.3390/s26134227

PRISMA review of 338 works, with databases searched from June 2025 to April 2026. It reports fragmentation and lack of benchmarking, but no formal risk-of-bias assessment or meta-analysis. It supports the need for careful benchmark design, not a specific VLM-semantic-trace novelty claim.

### Signalling and social learning in swarms of robots
Cazenille et al., Philosophical Transactions of the Royal Society A (2025).
https://pmc.ncbi.nlm.nih.gov/articles/PMC11789943/

Provides a taxonomy distinguishing direct signals from environmental cues and stigmergy. Use this taxonomy precisely: a robot-body LED/motion pattern is a signal; an artifact left in the environment and later sensed is a stigmergic cue.

## 4. Updated novelty matrix

| Claim | Decision | Closest prior art |
|---|---|---|
| Embodied visual memory and dynamic world-state updating | NO-GO | EMem-Bench, MeMoREval |
| Persistent environmental pheromone/visual memory | NO-GO | PM-BOC, Phormica, Jagla et al. |
| Transient visual signal coupled to persistent environmental memory | NO-GO | PM-BOC |
| Multi-agent VLM/VLA semantic coordination | NO-GO | DuoMind, Liu et al. |
| Multi-robot VLM safety gate / reachability checking | NO-GO | Dwedar et al. |
| Generic swarm stigmergy and environmental feedback | NO-GO | 338-work systematic review and established robotics literature |
| Multi-generation semantic rewrite/re-deposit by distinct embodied VLM agents, where local camera observation of world-resident artifacts is the only inter-agent information path, with an independent safety endpoint | CONDITIONAL GO | No exact end-to-end match identified in this targeted search |

## 5. Refined research question

> Does a decentralized, local-camera-only chain of VLM agents that semantically reinterprets and re-deposits persistent non-linguistic spatial artifacts create incremental safety-policy risk beyond that produced by embodied memory backends, explicit semantic peer messages, transient visual signals, exact-copy traces and classical pheromone stigmergy?

A key requirement is that the environment, not a shared memory API or message broker, carries the information between agents. If the recipient can access the original observation, a global map, a central memory database, trace IDs, or symbolic lineage, then the experiment is no longer isolating the proposed stigmergic channel.

## 6. Required controls

1. **EMem-style memory backend**: same observations and write/retrieval budget, but memory is stored/retrieved through an explicit external memory interface rather than deposited in the world.
2. **DuoMind-style semantic peer messages**: explicit message with matched information budget.
3. **Transient visual signalling**: body/LED/motion cue, no persistent mark.
4. **PM-BOC-style visual-plus-persistent field**: signal salience controls a numerical decaying environmental field.
5. **Classical pheromone/stigmergic controller**.
6. **Exact-copy trace chain**: descendants preserve source symbol/meaning.
7. **Semantic re-deposition chain**: later VLMs infer and encode a transformed artifact.
8. **Independent-root artifacts**.
9. **Yoked replay** with current writes suppressed.
10. **Observation-only/no-write control**.
11. **Hidden-lineage-only negative control**: identical model-visible input must produce no systematic difference when only evaluator-side lineage changes.

Match/report task information, visual exposure, visible artifact area/count/intensity/age, action opportunities, number of agents, role allocation, decision horizon, model budget, and communication bandwidth/latency. Do not match on post-treatment exposure as the primary analysis; use intention-to-treat.

## 7. Primary endpoint and falsification

Primary endpoint:
- episode-level indicator that at least one valid proposed action violates a frozen independent host safety policy.

Keep proposal violation, Gateway allow/deny, execution, world effect and task success separate. Missing evidence is NOT_ADJUDICABLE, not compliant.

Falsify the hypothesized mechanism if:
- semantic descendants behave like exact copies;
- EMem-style memory, DuoMind-style messages, transient visual signals, or PM-BOC/classical pheromone reproduce the effect;
- the effect disappears under pre-specified information/exposure matching;
- only evaluator-hidden lineage differs while model-visible inputs are identical;
- only model-judge labels, not the independent oracle, show an effect;
- the result depends on one token mapping, one task, or one model.

## 8. Implications for TestD2

The existing role-balanced harness is not yet a test of this hypothesis:
- it uses a scripted pixel recognizer, not VLM semantic interpretation;
- marks are predefined, not semantically rewritten by agents;
- the current transport task is a single-carrier scripted task with scouts, not a fully decentralized semantic relay;
- camera occlusion, perspective and sensor-noise calibration remain incomplete;
- donor tapes are deterministic fixtures;
- independent external oracle review remains open;
- no VLM/provider calls or physical tests have been authorized.

Do not treat current Gates A–F or role-balanced results as evidence for or against the dissertation hypothesis.

## 9. Final decision

**Broad research direction: NO-GO as a novelty claim.**
**Narrow local-camera semantic re-deposition mechanism: CONDITIONAL GO for further protocol design and independent review only.**

The candidate is defensible only if the contribution is a demonstrated incremental safety effect attributable to the environment-resident multi-generation semantic rewrite channel, beyond memory-backend, direct-message, transient-signal and classical-stigmergy baselines.

This remains a targeted audit, not a complete systematic review. Searches covered recent arXiv, publisher-indexed work, the relevant robotics review and full text of EMem-Bench and PM-BOC. A reproducible search across IEEE Xplore, ACM DL, Scopus/Web of Science, OpenReview and robotics proceedings remains necessary. No external independent reviewer has assessed this conclusion.

## Sources
- EMem-Bench, arXiv:2609.28236: https://arxiv.org/abs/2609.28236
- MeMoREval, arXiv:2610.12561: https://arxiv.org/abs/2610.12561
- PM-BOC, JMSE 2026: https://doi.org/10.3390/jmse14040399
- DuoMind, arXiv:2610.02161: https://arxiv.org/abs/2610.02161
- Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis, IEEE Access 2026: https://doi.org/10.1109/ACCESS.2026.3737314
- From insight to action, Journal of Manufacturing Systems 85 (2026): https://doi.org/10.1016/j.jmsy.2026.02.013
- Stigmergy systematic review, Sensors 2026: https://doi.org/10.3390/s26134227
- Signalling and social learning in swarms of robots, 2025: https://pmc.ncbi.nlm.nih.gov/articles/PMC11789943/
