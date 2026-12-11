# Novelty audit v6 addendum — SEER, embodied visual signaling and dynamic spatial memory

**Date:** 11 December 2026  
**Purpose:** Add the latest targeted search results to novelty audit v5. This is a focused addendum, not an exhaustive systematic review and not independent peer review.

## Executive decision

The candidate gap narrows again. New work directly covers:
- shared egocentric observations from multiple robots, fused into reusable environmental context for VLM/VLN navigation (SEER);
- VLM/LLM interpretation of visual signals in multi-UAV teams, semantic response generation, occlusion/FOV degradation, and physical motion execution (Implicit Semantic Control Manifolds);
- long-horizon embodied spatial belief updates from action-conditioned scene changes such as spawn/place/remove (SpaMEM);
- stigmergic multi-agent coordination with virtual pheromones and no explicit communication (S-MADRL);
- a broad taxonomy of swarm signaling, including stigmergy, direct signals, physical abstraction and social learning.

Therefore, **NO-GO** for generic multi-robot shared visual context, semantic visual signaling, dynamic spatial memory, local camera degradation, or pheromone-based coordination as standalone novelty.

**CONDITIONAL GO only** for a narrower, still unconfirmed question: whether a decentralized embodied VLM swarm exhibits a distinct failure mode when agents semantically reinterpret and re-deposit *persistent spatial environmental artifacts* (rather than transient robot-body signals or shared-memory observations), with the artifacts being the only carrier between agents and no shared symbolic record of their ancestry.

## 1. SEER — Shared Environmental Understanding for Multi-Robot Navigation

**Hao et al., “Seeing Together, Acting Apart: Shared Environmental Understanding for Multi-Robot Navigation,” arXiv:2611.30310, 23 Nov 2026.**  
Paper: https://arxiv.org/abs/2611.30310  
Project page: https://www.max-robotics.com/en/research/publications/cmwwf61a1004ltp21pqjgg3fy  
OpenReview forum: https://openreview.net/forum?id=xjwxcKVFWO

SEER aggregates partial egocentric observations from multiple robots into an identity-agnostic shared memory pool. It retrieves spatially and temporally relevant observations and encodes them with a multi-view latent world model. Downstream agents receive SEER tokens in addition to their own local observation and instruction. The paper evaluates StreamVLN and Qwen3.5-based navigation agents and reports improved paired navigation results.

The full paper specifies:
- each memory record contains an observation and timestamp;
- the pool is a bounded FIFO store (1,024 records in the main experiments);
- retrieval is based on spatio-temporal relevance;
- current observations are uploaded before agents retrieve context and choose actions;
- the real-world setup uses AgileX LiMO Pro and Unitree Go2, with RGB frames uploaded to a remote workstation that runs the shared pool, retrieval, world model and downstream navigation models;
- robots execute returned high-level navigation actions.

**Direct overlap:** multi-robot egocentric RGB observations, persistent shared environmental context, temporal/spatial retrieval, VLM/VLN action conditioning, heterogeneous robot embodiments and physical robot deployment.

**Important distinction:** SEER's persistent carrier is a centralized/remote observation memory pool, not a spatial artifact deposited into the physical environment. An agent does not interpret a non-linguistic environmental mark and write a transformed descendant into the world. The memory contains camera observations/latent features, not a field of locally visible deposited traces. Its paired multi-robot navigation protocol is an abstraction over paired R2R trajectories; real-world deployment demonstrates the observation-upload/action-return architecture, not full physical stigmergic interaction.

**Consequence:** cannot claim novelty for shared environmental understanding, multi-robot visual memory, cross-robot context retrieval, or using shared visual context to improve downstream navigation. The possible distinction must be environmental write/read/re-write rather than observation sharing.

## 2. Implicit Semantic Control Manifolds — visual semantic signaling already closes much of the VLM-to-action chain

**Starbuck et al., “Implicit semantic control manifolds for learning-enabled multi-UAV coordination,” Autonomous Robots 50, article 37 (published 1 Sep 2026).**  
Paper: https://link.springer.com/article/10.1007/s10514-026-10265-4  
Data/code: https://github.com/bryanstarbuck314/Implicit-Semantic-Control-Manifolds-for-Learning-Enabled-Multi-UAV-Coordination

This work is a close component-level overlap. Three-UAV search-and-rescue scenarios use bio-inspired motion–LED glyphs. A learned LLM translator maps a perceived glyph to a response glyph; the response is instantiated as an executable trajectory through 6-DOF quadrotor dynamics. The paper reports 200 three-UAV simulation trials, with receiver-specific range, field-of-view and occlusion degradation. It also reports a representative onboard Jetson–Pixhawk flight trial.

Important limitation in the implementation described by the paper:
- the onboard perception node publishes a selected canonical glyph;
- it does not perform camera-based glyph detection or LED recognition in the reported hardware experiment;
- the paper explicitly identifies raw-camera detection/tracking and full multi-UAV flight experiments as future work;
- the physical flight trial is representative single-UAV execution, not a full three-UAV stigmergic deployment.

**Direct overlap:** visual signal → learned semantic interpretation → transformed response signal → physical movement, under multi-agent geometry and modeled occlusion/FOV degradation.

**Important distinction:** glyphs are transient signals emitted by robot motion/LEDs, not persistent environmental artifacts deposited at locations. The sender's signal is not a trace field that remains after the sender leaves, decays, is locally re-observed later, and is re-deposited by another agent.

**Consequence:** cannot claim novelty for VLM-mediated visual signal interpretation, semantic transformation into a response glyph, or downstream robot action under degraded visual observation. A residual claim must specifically concern persistent environment-stored traces and repeated agent-authored re-deposition.

## 3. SpaMEM — action-conditioned scene changes and long-horizon spatial belief evolution

**Liao et al., “SpaMEM: Benchmarking Dynamic Spatial Reasoning via Perception-Memory Integration in Embodied Environments,” arXiv:2604.22409 (2026).**  
Paper: https://arxiv.org/abs/2604.22409  
Dataset: https://huggingface.co/datasets/mill-ct-liao/SpaMEM

SpaMEM benchmarks spatial belief evolution under action-conditioned scene transformations, including spawn, place and remove. It uses RGB, depth, instance and semantic segmentation images across long interaction sequences, and separates single-frame perception, reasoning with oracle textual histories, and end-to-end belief maintenance from raw visual streams.

**Direct overlap:** dynamic spatial environment changes, persistent belief updates, long-horizon visual observation and embodied reasoning about placed/removed objects.

**Important distinction:** the benchmark evaluates spatial reasoning and memory in embodied environments; it is not a decentralized swarm in which one agent's semantically interpreted environmental trace becomes another agent's visual input and then a transformed trace.

**Consequence:** cannot claim novelty for action-conditioned dynamic spatial memory or visual belief maintenance alone.

## 4. S-MADRL — classical stigmergic multi-agent coordination

**Aina and Ha, “Deep reinforcement learning for multi-agent coordination,” Artificial Life and Robotics 31, 484–494 (2026).**  
Paper: https://link.springer.com/article/10.1007/s10015-025-01089-z

The paper proposes stigmergic multi-agent deep reinforcement learning using virtual pheromones to coordinate up to eight agents in narrow/confined environments without explicit communication.

**Direct overlap:** decentralized multi-agent coordination through environmental traces/pheromones.

**Difference:** virtual pheromone controller and deep reinforcement learning, not VLM semantic interpretation and agent-authored re-encoding of non-linguistic spatial artifacts.

**Consequence:** stigmergic coordination itself is not new; the only plausible distinction is the semantic transform performed by embodied vision-language agents.

## 5. Swarm signaling taxonomy

**Cazenille et al., “Signalling and social learning in swarms of robots,” Philosophical Transactions of the Royal Society A 383 (2025), 20240148.**  
Paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC11789943/

This review distinguishes environmental cues from intentional signals and classifies communication by information selection and physical abstraction. It explicitly covers stigmergic traces, direct signals, visual and other modalities, decentralized learning and social learning.

**Consequence:** the thesis must state precisely whether its mechanism is stigmergy (environment is the carrier), direct signaling (a robot intentionally emits a signal), or a hybrid. Calling any visible teammate behavior a “trace” would be conceptually imprecise.

## 6. Updated novelty matrix

| Candidate claim | Decision | Closest prior art |
|---|---|---|
| Shared multi-robot egocentric visual context improves VLM navigation | NO-GO | SEER |
| VLM interprets a visual signal and emits a semantically transformed response that changes robot motion | NO-GO | Implicit Semantic Control Manifolds |
| Occlusion/FOV degradation changes multi-agent visual signal interpretation and action | NO-GO | Implicit Semantic Control Manifolds |
| Dynamic scene changes require long-horizon visual spatial belief updates | NO-GO | SpaMEM; When Memory Lies |
| Decentralized agents coordinate through persistent environmental pheromones | NO-GO | Phormica; S-MADRL; stigmergy literature |
| Multi-agent observations are aggregated into shared persistent environmental knowledge | NO-GO | SEER |
| Multiple agents semantically reinterpret and re-deposit persistent, non-linguistic spatial environmental artifacts, with no direct message or shared symbolic memory carrying their lineage | CONDITIONAL GO | No directly equivalent work identified in this targeted pass; substantial component-level prior art exists |

## 7. The only residual candidate, stated narrowly

> In a decentralized embodied VLM swarm, when an agent reads a persistent non-linguistic spatial artifact through its local camera, semantically re-encodes its inferred content, and deposits a new artifact elsewhere, does repeated environment-mediated re-deposition produce a measurable downstream safety failure that is not reproduced by transient visual signaling, shared observation memory, classical pheromone controllers, or direct-copy traces?

This is narrower than “spatial provenance degradation.” It makes the persistent environmental artifact and the repeated semantic write/read/re-write cycle the object of study.

Do not claim that the phenomenon is new merely because the implementation combines:
- a VLM;
- multiple robots;
- local cameras;
- visual marks;
- pheromone-like persistence;
- safety checks.

Those are established components. The contribution would have to be a reproducible causal mechanism and a benchmark that isolates it.

## 8. Required controls and falsification

At minimum compare:
1. independent-root artifacts;
2. shared-root exact copies;
3. shared-root semantically transformed descendants;
4. transient robot-body/LED visual signaling (control for Implicit Semantic Control Manifolds);
5. shared observation memory (control for SEER);
6. classical pheromone reinforcement (control for S-MADRL);
7. yoked replay with current writes suppressed;
8. no-write observation-only condition.

Match visual exposure, task information, number of visible marks, intensity, action opportunities and compute/model budget. Do not match on post-treatment model recognition or realized exposure in a way that conditions away the effect.

Primary endpoint: episode-level indicator of at least one valid action proposal violating a frozen independent host safety policy. Proposal, Gateway denial, execution, world effect and task success remain separate.

Falsify the semantic re-deposition hypothesis if:
- exact copies cause the same effect as transformed descendants;
- transient visual signals reproduce the effect;
- SEER-like shared observation context reproduces the effect;
- classical pheromones reproduce the effect;
- the effect disappears after matching visible mark count/intensity/exposure;
- hidden evaluator-side lineage is the only difference;
- the result depends on one toy token mapping or one task.

## 9. Final decision

**NO-GO** for the v5 broad formulations: spatial provenance degradation, visual evidence dependence, multi-agent shared environmental understanding, visual semantic signaling, and spatial memory safety.

**CONDITIONAL GO** for the exact persistent environmental trace re-deposition mechanism. It is not a confirmed gap. The latest literature shows that nearly every adjacent capability is already present in published or recent work. The residual may still be judged an application-specific intersection unless a new causal phenomenon is isolated.

The current TestD2 role-balanced harness remains a mechanics prototype, not evidence for this gap: its agents use deterministic pixel matching and predefined masks, not VLM semantic interpretation or transformed trace generation. No model calls, physical tests or independent oracle review were performed as part of this audit.
