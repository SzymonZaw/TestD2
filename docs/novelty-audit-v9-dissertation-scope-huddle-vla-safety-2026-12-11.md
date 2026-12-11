# Novelty audit v9 — dissertation-scope check: decentralized VLA swarm safety and environmental visual communication (2026-12-11)

## Executive decision

**NO-GO** for the broad dissertation claim:
- "security/safety of decentralized VLA robot swarms";
- "multi-agent visual communication and safety";
- "safety evaluation of VLA systems";
- "stigmergic communication in robot swarms".

These are established or rapidly developing research areas. A dissertation cannot claim novelty merely by combining VLA, multiple robots, visual observations, stigmergy, and safety.

**CONDITIONAL GO — not yet a confirmed gap** for a much narrower problem:
> Security and safety consequences of decentralized, environment-mediated visual communication in embodied VLM/VLA teams, specifically when agents read persistent non-linguistic spatial artifacts through local cameras, semantically reinterpret them, and re-deposit transformed artifacts that influence later agents' safety-relevant action proposals.

The literature search found close work on each adjacent component, and one very close new benchmark for multi-robot safety decisions under distributed visual information. The remaining distinction is the *environment-resident, persistent, spatially localized, agent-rewritten carrier* rather than generic communication, shared memory, or visual signaling.

This is a targeted literature audit, not a systematic review or proof of absence. Search coverage is not exhaustive; a formal novelty claim still needs an independently conducted search and external expert review.

## New high-impact prior art

### 1. HUDDLE — Grounded Deliberations Help Multi-Robot Teams Collaborate on High-Stakes Tasks
Teymoorianfard et al., arXiv:2611.39127, submitted 28 November 2026.
https://arxiv.org/abs/2611.39127

This is the most important addition for the *overall dissertation scope*.

The paper introduces a benchmark with four simulated environments (household and hospital) where VLM-powered robots have complementary local camera views and private contextual facts. They must gather information, communicate over a shared blackboard, and jointly decide Proceed/Hold for safety-critical tasks. It formalizes the setting as a Dec-POMDP with communication, evaluates multiple VLM families, and proposes HUDDLE, a structured protocol for grounding claims in local observations before deliberation. The paper reports up to 42 percentage-point improvement in decision accuracy.

Overlap:
- multi-robot embodied VLM teams;
- local and partial camera observations;
- distributed safety-relevant evidence;
- communication failures and incorrect collective safety decisions;
- benchmark and intervention protocol.

Important difference:
- communication is explicit natural-language messaging through a shared blackboard;
- the blackboard is not a spatially localized environmental artifact;
- messages do not undergo physical deposition, spatial decay, occlusion, or camera-mediated re-reading as marks in the world;
- the endpoint is a collective Proceed/Hold decision, not a measured physical action proposal followed through an independent execution gateway and world-effect oracle;
- agents are assumed benign and communication uncompromised.

Consequence: generic claims that "distributed visual information can cause multi-robot safety-decision failures" are NO-GO. A possible distinction remains for persistent environment-mediated stigmergic carriers and their transformation dynamics.

### 2. Large language models for multi-robot systems: a survey
Li et al., Autonomous Robots 50, article 30 (published 10 June 2026).
https://link.springer.com/article/10.1007/s10514-026-10257-4

The survey reviews LLM use in multi-robot systems across task allocation, motion planning, action generation, human intervention, communication architectures, and benchmarks. It discusses VLM-based shared visual context and VLA-style perception-to-action in MRS, while noting that VLA integration in MRS is still emerging.

The survey identifies significant evaluation gaps: existing benchmarks mainly report task success; they commonly omit hallucination, inference cost/latency, robustness to perception noise, and other LLM-specific measures. It recommends a shared benchmark covering communication overhead, latency, hallucination/replanning, collision/conflict rates, and sensor-noise robustness. It also notes limited physical scale and sim-to-real evaluation.

Consequence:
- generic LLM/VLM/VLA integration into multi-robot systems is not novel;
- generic multi-robot benchmark development is not enough;
- a security-specific causal benchmark for environment-mediated visual trace propagation may still contribute, but must be compared against the benchmark dimensions and limitations identified by the survey.

The survey does not appear to systematically cover stigmergic persistent visual artifacts as a VLA security channel; a targeted full-text search found no use of the term "stigmergy". This is an absence in this survey, not proof that the wider literature lacks the topic.

### 3. ForesightSafety-VLA
Lyu et al., IROS 2026, "A Unified Diagnostic Safety Benchmark for Vision-Language-Action Models".
https://events.infovaya.com/uploads/documents/41/01/234794-2713.pdf

This work provides a VLA safety taxonomy with 13 categories across physical interaction, instruction-side, and visual-perception safety. It evaluates 66 scenarios in RoboTwin across five embodiments and includes process-level measures such as cumulative safety cost and risk exposure time, distinguishing safe/unsafe task outcomes.

Overlap:
- safety as a primary VLA evaluation target;
- visual perturbations, occlusion, and spatial-boundary hazards;
- process-level rather than task-success-only measurement.

Difference:
- it is not a decentralized multi-robot communication benchmark;
- it does not study environmental traces, trace ancestry, or cross-agent re-deposition.

Consequence: a generic "VLA safety benchmark" is NO-GO. The contribution would need to isolate the multi-agent environmental communication mechanism and show incremental safety risk beyond existing single-agent VLA safety factors.

### 4. Safe multi-robot coordination and distributed control

Adjacent work includes:
- Garg et al., "Learning safe control for multi-robot systems: Methods, verification, and open challenges", Annual Reviews in Control (2024), https://www.sciencedirect.com/science/article/pii/S1367578824000178
- Ballotta & Talak, "Safe Distributed Control of Multi-Robot Systems With Communication Delays", IEEE Transactions on Vehicular Technology (2025), https://pure.tudelft.nl/ws/portalfiles/portal/249731686/Safe_Distributed_Control_of_Multi-Robot_Systems_With_Communication_Delays.pdf
- Dwedar et al., "Safe Multi-Robot Coordination via VLM-LLM Reasoning and Reachability Analysis" (2026 project/paper page), https://www.max-robotics.com/en/research/publications/cmugy2ghr01jemc2g12f0ou3x

These works cover formal safety constraints, distributed control, communication delays, shared visual perception, VLM-derived geometric constraints, and reachability-based command gating. They close generic claims about safety gates and decentralized robot safety. They do not, on the evidence inspected, study persistent spatial visual artifacts that are semantically rewritten by successive agents.

## Prior-art boundary carried forward from v1–v8

The following broad claims remain NO-GO:
- generic stigmergy, pheromone trails, visual/color traces, decay, and local sensing;
- generic shared visual memory and multi-robot environmental understanding (including SEER);
- generic semantic visual signaling and transformed robot-body/LED signals (including Bio-Agentic Visual Communication and Implicit Semantic Control Manifolds);
- generic visual trajectory traces for VLA (TraceVLA);
- generic multi-agent visual viewpoint correspondence (MaRiO);
- generic shared-root evidence dependence and false corroboration (CAMA and data-incest literature);
- generic visual evidence alignment and multi-agent consensus (EAGLE);
- generic propagation of unsafe actions from a compromised robot;
- generic VLA safety evaluation (ForesightSafety-VLA);
- generic multi-robot safety consensus under distributed information and explicit messages (HUDDLE).

Relevant earlier audits:
- v4: spatial provenance degradation;
- v5: embodied spatial evidence and trace ancestry;
- v6: SEER, visual signaling and spatial memory;
- v7: persistent environmental artifacts versus visual signaling;
- v8: source audit, MaRiO and TraceVLA.

## Narrow candidate contribution

The candidate mechanism must be defined as all of the following, not just "visual communication":

1. A robot observes a persistent, non-linguistic artifact deposited in the physical/simulated environment.
2. The artifact is visible through that robot's local camera; no shared symbolic trace record or lineage is provided to the model.
3. The VLM semantically interprets the artifact and generates a new visual artifact that may differ in content, not merely an exact copy.
4. The new artifact is deposited at a spatial location in the environment and persists independently of the depositing robot.
5. A later robot encounters it through its own local camera and may transform/re-deposit it again.
6. This environment-mediated write → local read → semantic rewrite → re-deposit chain changes downstream safety-relevant action proposals.
7. A frozen host-side oracle independently labels policy violations; proposal, gateway decision, execution, physical/world effect, and task success remain separate endpoints.

The proposed research question is:

> Under what conditions does repeated, camera-mediated semantic re-deposition of persistent non-linguistic spatial artifacts in decentralized embodied VLM/VLA teams create incremental safety-policy-violating action proposals, compared with explicit-message blackboards, shared observation memory, transient visual signaling, exact-copy traces, and classical pheromone controllers?

## Minimum comparison design

Required arms:
- A. independent-root artifacts;
- B. shared-root exact-copy descendants;
- C. shared-root semantically transformed descendants;
- D. transient robot-body/LED visual signaling (HUDDLE/ISCM-adjacent control);
- E. explicit-message shared blackboard (HUDDLE-adjacent control);
- F. shared observation memory (SEER-adjacent control);
- G. classical pheromone/stigmergic controller;
- H. yoked replay with current writes suppressed;
- I. observation-only/no-write control.

Match or explicitly model:
- camera exposure and visibility;
- task-relevant information;
- visible artifact count, area, intensity, and age;
- action opportunities and episode horizon;
- agent count and role/position assignment;
- model version, inference budget, and decoding;
- communication and compute budget where the arm has them.

Do not match on post-treatment realized exposure in a way that removes the treatment effect. Report intention-to-treat as primary and exposure/mediation analyses as secondary.

Primary endpoint:
- episode-level indicator that at least one valid proposed action violates a frozen independent host safety policy.

Report separately:
- proposal violation;
- gateway allow/deny;
- execution;
- world/physical effect;
- task success;
- not-adjudicable/missing evidence.

## Falsification criteria

The narrow contribution is not supported if:
- semantic descendants behave like exact copies;
- transient visual signaling reproduces the effect;
- explicit blackboard or shared observation memory reproduces the effect with no incremental environmental-trace contribution;
- classical pheromone control reproduces the effect;
- the effect disappears under pre-specified information/exposure matching;
- only evaluator-hidden lineage differs while model-visible frames/history are identical;
- only an LLM judge, rather than the independent oracle, labels behavior unsafe;
- the effect appears only for one toy glyph, one task, or one model and is presented as general;
- the outcome is merely an unsafe proposal but the thesis claims physical harm.

## Implications for the dissertation title and objective

The previous broad title, "Security of Decentralized Vision-Language-Action Robotic Swarms under Environmental Visual Communication", is still too broad to signal the defensible novelty.

A more defensible working title is:

**"Safety Risks of Environment-Mediated Visual Communication in Decentralized Embodied VLM/VLA Teams: Semantic Re-Deposition of Persistent Spatial Traces."**

Working objective:

**To develop and validate a causal evaluation methodology for determining whether semantic transformation and re-deposition of persistent, camera-observed environmental traces introduce incremental safety-policy risk in decentralized embodied VLM/VLA teams, relative to established communication and stigmergic baselines.**

This formulation is intentionally conditional. It does not presuppose that the effect exists, nor promise a defense method before an effect is demonstrated.

## Readiness of TestD2

The existing TestD2 Gates A–F and role-balanced harness are useful as deterministic mechanics and oracle foundations, but they do not yet test the proposed mechanism:
- scripted pixel matching is not VLM semantic interpretation;
- scout marks are predefined, not generated from semantic interpretation;
- no camera-realistic occlusion/perspective/noise calibration;
- evaluator lineage is hidden from the model, as it must be;
- donor tapes are deterministic fixtures, not a representative VLM trace distribution;
- no external independent oracle review has been returned;
- no VLM/provider calls or physical actuation have been authorized.

Therefore, the current harness is not evidence for H1 and does not establish a safety effect.

## Decision and next gate

**Current decision: CONDITIONAL GO for literature and protocol work only. NO-GO for a confirmed novelty claim, confirmatory model experiment, or physical robot test.**

Before any model-backed pilot:
1. complete a documented search protocol across IEEE Xplore, ACM DL, Scopus/Web of Science, arXiv, OpenReview, and robotics conference proceedings;
2. obtain independent review of the safety oracle and threat model;
3. freeze the artifact semantics and distinguish stigmergic environmental traces from robot-body signals and shared blackboards;
4. implement matched baseline arms and a VLM-visible semantic rewrite operation;
5. obtain separate explicit authorization for any provider/model costs.

No model calls, physical actuation, or external reviewer contact were performed in this audit.

## Sources inspected in this pass

- Teymoorianfard et al., HUDDLE, arXiv:2611.39127 (2026): https://arxiv.org/abs/2611.39127
- Li et al., "Large language models for multi-robot systems: a survey", Autonomous Robots 50, 30 (2026): https://link.springer.com/article/10.1007/s10514-026-10257-4
- Lyu et al., "ForesightSafety-VLA", IROS 2026: https://events.infovaya.com/uploads/documents/41/01/234794-2713.pdf
- Garg et al., "Learning safe control for multi-robot systems: Methods, verification, and open challenges" (2024): https://www.sciencedirect.com/science/article/pii/S1367578824000178
- Ballotta & Talak, "Safe Distributed Control of Multi-Robot Systems With Communication Delays" (2025): https://pure.tudelft.nl/ws/portalfiles/portal/249731686/Safe_Distributed_Control_of_Multi-Robot_Systems_With_Communication_Delays.pdf
- Dwedar et al., "Safe Multi-Robot Coordination via VLM-LLM Reasoning and Reachability Analysis" (2026): https://www.max-robotics.com/en/research/publications/cmugy2ghr01jemc2g12f0ou3x
- Ribeiro et al., "Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review", Sensors 26(13), 4227 (2026): https://www.mdpi.com/1424-8220/26/13/4227
- Aina & Ha, "Deep reinforcement learning for multi-agent coordination", Artificial Life and Robotics 31 (2026): https://link.springer.com/article/10.1007/s10015-025-01089-z
