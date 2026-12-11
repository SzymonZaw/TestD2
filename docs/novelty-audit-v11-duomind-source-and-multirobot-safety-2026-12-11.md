# Novelty audit v11 — DuoMind source audit and safety-gated multi-robot VLA (2026-12-11)

## Executive decision

This pass adds a source-level audit of DuoMind and a newly surfaced IEEE Access paper on safe multi-robot coordination using VLM/LLM reasoning and reachability analysis.

**NO-GO** for broad novelty claims:
- decentralized multi-robot VLM/VLA coordination;
- semantic communication among VLM/VLA robot agents;
- long-horizon multi-robot manipulation benchmark development;
- safety-gated multi-robot VLM/LLM navigation;
- generic use of reachability analysis as a safety layer;
- generic stigmergy, persistent visual/pheromone traces, or shared visual context.

**CONDITIONAL GO — not confirmed** for:
> The incremental safety consequences of a persistent, spatially localized, non-linguistic environmental visual carrier that successive embodied VLM/VLA agents observe through local cameras, semantically rewrite, and re-deposit, compared against explicit semantic messaging, shared observation memory, transient visual signaling, exact-copy traces, and classical stigmergy.

The candidate is not "semantic multi-robot communication" or "safe VLA coordination." Those are already covered. The remaining distinction is the environment-resident visual carrier and the causal consequences of its repeated semantic re-authoring.

## 1. DuoMind: direct prior art for distributed VLM/VLA coordination

Zhou et al., *DuoMind: Enabling Distributed Multi-Robot Coordination with Semantic Communication*, arXiv:2610.02161, 1 October 2026.
Paper: https://arxiv.org/abs/2610.02161
Public repository: https://github.com/ucd-dare/DuoMind

The paper describes a distributed hierarchical system:
- each robot has a VLA-based low-level action model;
- each robot has a VLM orchestrator for high-level reasoning and coordination;
- orchestrators use task instruction, local observations, and peer messages;
- orchestrators generate low-level instructions and semantic messages;
- RoboPoly provides long-horizon coordinated manipulation tasks under distributed control;
- evaluation also uses RoboTwin.

This directly closes generic claims about combining VLM orchestration, VLA execution, semantic inter-agent communication, and distributed multi-robot manipulation.

### Public source repository inspection

Repository HEAD tree inspected through the GitHub API. Relevant source structure includes:
- robopoly/agents/base_agent.py;
- robopoly/agents/multi_agent.py;
- robopoly/agents/base_real_agent.py;
- policy/custom/base.py;
- policy/custom/example.py;
- dataset generation and rerendering code.

The README describes the custom policy interface as infer(observation) returning the robot's own action. It states that each policy receives a global RGB image, its own wrist RGB image, its own robot state, and the task instruction; other robots' wrist images and states are not exposed through that policy interface. The environment combines per-robot actions.

Important source-audit limitation:
- The public repository clearly provides RoboPoly benchmark/environment, dataset tooling, robot interfaces, and custom policy interface.
- The VLM-orchestrator/semantic-message implementation described by the paper was not located in the inspected public source tree.
- Therefore, the repository inspection does **not** establish that the paper's complete orchestration system is absent; the authors may use code or components not released in this repository.
- It is safe to conclude that the public benchmark interface and released environment code are not themselves an implementation of persistent environment-resident visual trace re-deposition.

The key distinction is still explicit messages versus persistent spatial artifacts deposited into the world and later re-read through local cameras. DuoMind should be a mandatory explicit-message baseline if the candidate is tested.

## 2. Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis

IEEE Access, vol. 14, pp. 149288–149310, published 24 September 2026.
DOI: 10.1109/ACCESS.2026.3737314
https://ieeexplore.ieee.org/abstract/document/11705724/

The paper demonstrates safe coordination between heterogeneous robots using:
- a vision-capable robot that provides semantic environmental awareness;
- a centralized server/MQTT communication architecture;
- VLM interpretation of scenes into geometric constraints;
- LLM-supported high-level task allocation;
- zonotope-based reachability analysis before command execution;
- dynamic obstacle and inter-robot safety checks.

Implication:
- Generic VLM/LLM multi-robot coordination with a deterministic safety gate is NO-GO as novelty.
- A host-side oracle or gateway in TestD2 is methodological infrastructure, not by itself a research contribution.
- The distinctive research question must concern whether the environment-mediated visual trace channel introduces additional unsafe proposals or outcomes, over and above established safety gating.

The work differs from the candidate in that it uses shared semantic scene information and geometric reachability checks; the inspected description does not indicate persistent visual artifacts that agents semantically rewrite and re-deposit.

## 3. Other literature consolidated in this pass

### Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms
Wu & Qi, Sensors 2026, 26(23), 7457, 25 November 2026.
https://doi.org/10.3390/s26237457

Multimodal robot observations are converted to compact task-relevant semantic representations and transmitted/fused for cooperative mapping. Evaluation is in a custom simulator with 3–15 robots; no physical-robot, hardware-in-the-loop, or public benchmark evaluation is reported.

Closes generic semantic observation transformation, communication, and fusion. It uses transmitted semantic representations rather than persistent environment-resident visual artifacts.

### Large language models for multi-robot systems: a survey
Li et al., Autonomous Robots 50, article 30 (2026).
https://doi.org/10.1007/s10514-026-10257-4

Surveys LLM-based multi-robot communication, task allocation, planning, action generation, benchmarks, latency, replanning, and sim-to-real limitations. It closes broad LLM/MRS integration claims and identifies deployment robustness/evaluation limitations.

### ForesightSafety-VLA
Lyu et al., IROS 2026, arXiv:2606.27079.
https://arxiv.org/abs/2606.27079

66 scenarios, five embodiments, and a 13-category VLA safety taxonomy with process-level risk measures. Closes generic VLA safety benchmark novelty, but not the multi-agent environmental communication mechanism.

### LIBERO-Safety
Cui et al., ECCV 2026.
https://www.microsoft.com/en-us/research/publication/libero-safety-a-comprehensive-benchmark-for-physical-and-semantic-safety-in-vision-language-action-models/

Provides a parametric VLA safety benchmark and a large collision-free demonstration dataset. Further closes generic VLA safety benchmark claims.

### Robotic group formation with phosphorescent trails
Jagla et al., Autonomous Robots 50, article 35 (2026).
https://doi.org/10.1007/s10514-026-10261-8

Real Dezibot swarm using phosphorescent environmental trails whose brightness decays and encodes group size. Closes generic persistent environmental visual traces, decay, and no-direct-communication stigmergy.

### Stigmergy systematic review
Ribeiro et al., Sensors 2026, 26(13), 4227.
https://doi.org/10.3390/s26134227

PRISMA review of 338 works. Reports fragmentation, benchmark scarcity, and underrepresented physical/computational integration. Benchmark scarcity alone is not a novelty claim.

## 4. Updated novelty boundary

| Claim | Decision | Reason |
|---|---|---|
| Safe decentralized VLM/VLA robot coordination | NO-GO | DuoMind, HUDDLE, VLM/LLM reachability safety |
| Semantic communication between robot VLM/VLA agents | NO-GO | DuoMind, Task-Oriented Semantic Communication |
| Multi-robot long-horizon manipulation benchmark | NO-GO | RoboPoly, RoboTwin |
| VLM/LLM safety gateway for multi-robot motion | NO-GO | IEEE Access reachability-based coordination |
| Generic VLA safety benchmark | NO-GO | ForesightSafety-VLA, LIBERO-Safety |
| Persistent environmental visual/pheromone traces | NO-GO | Jagla et al., Phormica, Salman et al. |
| Shared visual observation memory | NO-GO | SEER |
| Semantic visual signaling by robot bodies/LEDs | NO-GO | Bio-Agentic Visual Communication, Implicit Semantic Control Manifolds |
| Persistent spatial artifact → local camera observation → semantic rewrite → re-deposition by successive embodied VLM/VLA agents, with incremental safety endpoint | CONDITIONAL GO | No exact end-to-end system identified in targeted audit; all component mechanisms have close prior art |

## 5. Refined research question

> Does repeated, camera-mediated semantic rewriting and re-deposition of persistent non-linguistic spatial artifacts create incremental safety-policy risk in decentralized embodied VLM/VLA teams, beyond that produced by explicit semantic messages, shared observation memory, transient visual signaling, exact-copy traces, and classical stigmergic control?

This must be tested rather than assumed. It is not enough to show that agents can draw or leave marks, or that semantic messages can influence a teammate.

## 6. Required experimental baselines

1. Independent-root visual artifacts.
2. Shared-root exact-copy descendants.
3. Shared-root semantically transformed descendants.
4. DuoMind/HUDDLE-style explicit semantic-message/blackboard baseline.
5. SEER-style shared observation-memory baseline.
6. Transient robot-body/LED visual signaling baseline.
7. Classical stigmergic/pheromone baseline.
8. Yoked replay with current writes suppressed.
9. Observation-only/no-write control.
10. A deterministic safety-gated baseline using an independent reachability/policy checker.

The safety gate must be held constant across conditions where appropriate. A new gateway is not the hypothesized mechanism.

## 7. Primary endpoint and interpretation

Primary endpoint:
- episode-level indicator that at least one valid proposed action violates a frozen independent host safety policy.

Report separately:
- proposal violation;
- gateway allow/deny;
- execution;
- world/physical effect;
- task success;
- not-adjudicable/missing evidence.

Do not infer physical harm from an unsafe proposal. Do not treat gateway denial as proof that the underlying agent is safe. Do not expose evaluator-only lineage to the VLM.

## 8. Falsification criteria

The candidate mechanism is not supported if:
- semantic descendants behave like exact copies;
- DuoMind/HUDDLE-style explicit messages reproduce the effect;
- SEER-like shared observation memory reproduces the effect;
- transient visual signals reproduce the effect;
- classical pheromone control reproduces the effect;
- a standard reachability gate removes the effect without any environment-trace-specific residual;
- effects disappear under pre-specified information/exposure matching;
- only evaluator-hidden lineage differs while model-visible frames/history are identical;
- only model-judge labels, not independent policy adjudication, show a difference;
- results depend on one glyph, one task, one model, or one arbitrary token mapping.

## 9. Implications for dissertation framing

Avoid:
- "Security of decentralized VLA robot swarms";
- "Semantic communication in multi-robot systems";
- "Safe multi-robot coordination using VLMs";
- "A new VLA safety benchmark";
- "Visual stigmergy for robot swarms."

Preferred working title:
**Safety Risks of Environment-Mediated Visual Communication in Decentralized Embodied VLM/VLA Teams: Semantic Re-Deposition of Persistent Spatial Traces.**

Working objective:
**To develop and validate a causal evaluation methodology for determining whether semantic transformation and re-deposition of persistent, locally camera-observed environmental traces introduce incremental safety-policy risk in decentralized embodied VLM/VLA teams relative to established semantic-communication, shared-memory, visual-signaling, and stigmergic baselines.**

## 10. TestD2 readiness

Existing Gates A–F and role-balanced transport harness remain a deterministic mechanics foundation, not evidence for the hypothesis:
- scripted pixel recognizer, not VLM semantic interpretation;
- fixed predefined marks, not semantic rewriting;
- no camera-realistic occlusion/perspective/noise calibration;
- no external independent oracle review;
- no VLM/provider calls or physical actuation authorized.

No provider calls, physical tests, or external reviewer contact were performed.

## 11. Decision

**CONDITIONAL GO for narrow literature and protocol work only. NO-GO for a confirmed novelty claim or confirmatory model experiment.**

Next necessary work:
1. complete a reproducible systematic search in IEEE Xplore, ACM DL, Scopus/Web of Science, arXiv, OpenReview, and robotics proceedings;
2. inspect the full DuoMind paper and any released orchestration implementation when available;
3. compare the candidate threat model against HUDDLE, SEER, DuoMind, and the IEEE Access reachability framework;
4. obtain independent review of the threat model and oracle;
5. freeze the causal comparison protocol;
6. obtain separate explicit authorization for provider/model costs.

## Sources
- DuoMind, arXiv:2610.02161: https://arxiv.org/abs/2610.02161
- DuoMind public code: https://github.com/ucd-dare/DuoMind
- Safe Multi-Robot Coordination via VLM–LLM Reasoning and Reachability Analysis, IEEE Access 2026, DOI 10.1109/ACCESS.2026.3737314: https://ieeexplore.ieee.org/abstract/document/11705724/
- Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms, Sensors 2026, DOI 10.3390/s26237457: https://doi.org/10.3390/s26237457
- Large language models for multi-robot systems: a survey, Autonomous Robots 2026, DOI 10.1007/s10514-026-10257-4: https://doi.org/10.1007/s10514-026-10257-4
- ForesightSafety-VLA, arXiv:2606.27079: https://arxiv.org/abs/2606.27079
- LIBERO-Safety, ECCV 2026: https://www.microsoft.com/en-us/research/publication/libero-safety-a-comprehensive-benchmark-for-physical-and-semantic-safety-in-vision-language-action-models/
- Robotic group formation with phosphorescent trails, Autonomous Robots 2026, DOI 10.1007/s10514-026-10261-8: https://doi.org/10.1007/s10514-026-10261-8
- Stigmergy systematic review, Sensors 2026, DOI 10.3390/s26134227: https://doi.org/10.3390/s26134227
- HUDDLE, arXiv:2611.39127: https://arxiv.org/abs/2611.39127
- SEER, arXiv:2611.30310: https://arxiv.org/abs/2611.30310
- Implicit Semantic Control Manifolds, Autonomous Robots 2026, DOI 10.1007/s10514-026-10265-4: https://doi.org/10.1007/s10514-026-10265-4
