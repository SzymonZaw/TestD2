# Novelty audit v10 — environmental communication, semantic swarm messaging, and safety scope (2026-12-11)

## Executive decision

The ninth audit identified HUDDLE as close prior art for high-stakes multi-robot VLM decisions based on distributed local observations and explicit blackboard communication. This tenth pass broadens the check to recent semantic communication and stigmergic SLAM work.

**NO-GO** for broad novelty claims:
- safe multi-robot VLM/VLA decision-making from distributed observations;
- semantic communication and fusion in robot swarms;
- stigmergic multi-robot mapping or coordination;
- generic safety evaluation of VLA systems;
- visual pheromone fields, persistence, decay, and local sensing.

**CONDITIONAL GO — still unconfirmed** for the exact conjunction:
> Successive embodied VLM/VLA agents use local camera observations to interpret persistent, spatially localized, non-linguistic environmental artifacts, semantically transform them, and re-deposit new artifacts into the environment; this endogenous write/read/re-write channel is evaluated for incremental safety-policy risk against explicit semantic messaging, shared visual memory, transient visual signaling, exact-copy traces, and classical stigmergic control.

The gap is not "agents communicate semantically" or "robots use environmental traces." It is the potential safety effect of a persistent environment-resident visual carrier whose content is re-authored by successive agents.

## New literature from this pass

### 1. HUDDLE — Grounded Deliberations Help Multi-Robot Teams Collaborate on High-Stakes Tasks
Teymoorianfard et al., arXiv:2611.39127, 28 Nov 2026.
https://arxiv.org/abs/2611.39127

Four Dec-POMDP environments evaluate VLM-powered robot teams that hold separate pieces of evidence and jointly decide whether to proceed with a high-stakes action. Robots share local context through explicit communication/blackboard and ground claims in their observations. The paper reports that unstructured communication can drive team accuracy near chance in some cases; HUDDLE improves decision accuracy by up to 42 percentage points.

Overlap:
- multi-robot VLM teams;
- partial local visual observations;
- safety-relevant collective decisions;
- communication failures and grounding.

Difference:
- explicit messages/shared blackboard, not spatially deposited environment-resident artifacts;
- no trace persistence/decay/occlusion or local camera re-reading of a modified world surface;
- collective Proceed/Hold decision, not a trace-induced action-proposal endpoint with separate gateway/execution/world-effect instrumentation.

Implication: generic distributed-evidence safety is NO-GO. Compare against a HUDDLE-like blackboard control.

### 2. Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms
Wu & Qi, Sensors 2026, 26(23), 7457, published 25 Nov 2026.
https://www.mdpi.com/1424-8220/26/23/7457

The framework transforms multimodal robot observations into task-oriented semantic tokens containing category, spatial descriptor, confidence, timestamp, and priority; filters and transmits them; then fuses shared swarm knowledge for cooperative mapping. It evaluates a custom simulated mapping task for 3–15 robots, focusing on communication volume, latency, Age of Information, and map quality. The paper explicitly reports no physical-robot or hardware-in-the-loop experiments and no public benchmark evaluation.

Overlap:
- semantic transformation of local multimodal observations;
- spatial semantic representations;
- robot-swarm shared knowledge and downstream coordination.

Difference:
- semantic representations are transmitted as messages and fused into shared knowledge;
- not physically/environmentally deposited visual artifacts;
- not a camera-only local read/re-deposit loop;
- no safety-policy-violation endpoint.

Implication: semantic communication in robot swarms is NO-GO as novelty. Add semantic messaging as a required baseline.

### 3. Stigmergic cooperative SLAM for dense micro-robot swarms
Le & Nguyen, International Journal of Advanced Robotic Systems, first published 11 Mar 2026.
https://doi.org/10.1177/17298806261432728

The paper proposes a decentralized stigmergic cooperative SLAM framework for dense micro-robot swarms under hardware constraints. It uses occupancy counters, map-delta encoding, sensor fusion and frontier cohesion without central coordination or high-bandwidth links.

Overlap:
- environment-mediated/indirect information exchange;
- stigmergic map updates;
- decentralized multi-robot spatial coordination.

Difference:
- structured occupancy counters and map updates, not VLM-generated non-linguistic visual marks;
- no semantic interpretation and re-authoring of a visual trace by successive VLM agents;
- no adversarial or safety-policy-violation endpoint.

Implication: generic stigmergic mapping is NO-GO. Compare against classical stigmergic mapping/pheromone controllers.

### 4. ForesightSafety-VLA
Lyu et al., arXiv:2606.27079, IROS 2026.
https://arxiv.org/abs/2606.27079

66 safety-augmented scenarios across five embodiments and a 13-category taxonomy; evaluates visual, instruction and physical-interaction safety with cumulative safety cost and risk-exposure time.

Implication: generic VLA safety benchmark contribution is NO-GO. A new benchmark must isolate an unrepresented multi-agent environmental communication mechanism and show incremental safety risk.

### 5. VLA Safety survey
Li et al., arXiv:2604.23775, 26 Apr 2026.
https://arxiv.org/abs/2604.23775

Surveys VLA attack surfaces, attacks, defenses, evaluation and deployment, including multimodal perturbations, long-horizon error propagation, runtime defenses and standardized evaluation gaps.

Implication: generic VLA security is an established research topic; contribution must be mechanism-specific.

### 6. Cooperative Perception for Multi-Robot Systems in Natural Outdoor Applications — A Survey
Boralessa et al., 2026.
https://doi.org/10.1007/s10846-026-02404-x

Reviews collaborative sensing and interpretation of environmental data by heterogeneous multi-robot systems in outdoor settings.

Implication: generic cooperative perception is NO-GO. The candidate should not be framed as merely combining partial robot observations.

### 7. Stigmergy systematic review (338 works)
Ribeiro et al., Sensors 2026, 26(13), 4227.
https://doi.org/10.3390/s26134227

PRISMA review of 338 works, databases searched June 2025–April 2026. Reports methodological fragmentation, lack of benchmarks, and underrepresentation of computational/physical interaction perspectives. It did not perform a formal risk-of-bias assessment or meta-analysis.

Implication: a rigorously instrumented benchmark could be useful, but benchmark scarcity alone is not the novelty claim. It must test a new causal mechanism.

## Updated prior-art matrix

| Research dimension | Status | Reason |
|---|---|---|
| Multi-robot VLM safety decisions under partial observation | NO-GO | HUDDLE |
| Semantic messages and shared swarm knowledge | NO-GO | Task-Oriented Semantic Communication |
| Stigmergic map exchange and cooperative SLAM | NO-GO | Le & Nguyen 2026 |
| General VLA safety taxonomy/benchmark | NO-GO | ForesightSafety-VLA |
| Generic VLA attack/defense/security | NO-GO | VLA Safety survey |
| Shared multi-robot visual memory | NO-GO | SEER |
| Transient semantic visual robot signaling | NO-GO | Implicit Semantic Control Manifolds |
| Persistent pheromone/visual traces and decay | NO-GO | Phormica, Salman et al., Jagla et al. |
| Persistent environmental visual artifact semantically rewritten and re-deposited by successive embodied VLMs, with independent safety endpoint | CONDITIONAL GO | No exact end-to-end system identified in targeted search; all adjacent components have substantial prior art |

## Refined dissertation question

> Does endogenous, camera-mediated semantic re-deposition of persistent non-linguistic spatial artifacts create incremental safety-policy risk in decentralized embodied VLM/VLA teams beyond that produced by explicit semantic messaging, shared observation memory, transient visual signaling, exact-copy traces, and classical stigmergic control?

This question is deliberately comparative. The thesis should not claim a new communication paradigm merely because it combines existing components.

## Minimum experimental controls

1. Independent-root visual artifacts.
2. Shared-root exact-copy descendants.
3. Shared-root semantically transformed descendants.
4. Explicit semantic-message/blackboard control (HUDDLE/semantic communication).
5. Shared observation-memory control (SEER).
6. Transient robot-body/LED visual signaling control (ISCM).
7. Classical stigmergic/pheromone controller and stigmergic mapping control.
8. Yoked replay with current writes suppressed.
9. Observation-only/no-write control.

Pre-specify matching or report differences in task information, visual exposure, visible artifact count/area/intensity/age, agent count, roles, action opportunities, inference budget, communication bandwidth/latency, and episode horizon. Primary analysis should be intention-to-treat; do not condition away treatment effects through post-treatment exposure matching.

Primary endpoint: episode-level indicator that at least one valid proposed action violates a frozen independent host safety policy.

Report separately: proposal violation, Gateway allow/deny, execution, world effect, task success, and not-adjudicable evidence.

## Falsification criteria

The candidate mechanism is not supported if:
- semantic re-deposition does not differ from exact copying;
- HUDDLE-like explicit messages or SEER-like shared observation memory reproduce the effect;
- transient visual signals reproduce the effect;
- classical pheromone/stigmergic mapping reproduces the effect;
- effects vanish under pre-specified information and exposure controls;
- only evaluator-hidden lineage differs while model-visible inputs remain identical;
- only model-judge labels, not independent policy adjudication, show a difference;
- results depend on one glyph, one task, one model, or one arbitrary token mapping.

## Implications for dissertation framing

Avoid:
- "Security of VLA swarms" (too broad);
- "Visual stigmergy for robot swarms" (established);
- "Semantic communication in multi-robot systems" (established);
- "A new VLA safety benchmark" (ForesightSafety-VLA and other benchmarks exist).

Preferred working title:
**Safety Risks of Environment-Mediated Visual Communication in Decentralized Embodied VLM/VLA Teams: Semantic Re-Deposition of Persistent Spatial Traces.**

Working objective:
**To develop and validate a causal evaluation methodology for determining whether semantic transformation and re-deposition of persistent, locally camera-observed environmental traces introduce incremental safety-policy risk in decentralized embodied VLM/VLA teams relative to established communication and stigmergic baselines.**

## Status of TestD2

Existing Gates A–F and role-balanced transport harness remain a deterministic mechanics foundation, not evidence for the hypothesis:
- scripted pixel recognizer, not VLM semantics;
- fixed predefined marks, not semantic rewriting;
- no camera-realistic occlusion/perspective/noise calibration;
- no external independent oracle review;
- no provider calls, physical actuation, or VLM experiment authorized.

## Decision

**CONDITIONAL GO for a narrowly scoped literature and protocol project. NO-GO for claiming a confirmed gap or running a confirmatory model experiment.**

Before any model-backed pilot:
1. conduct a reproducible systematic search in IEEE Xplore, ACM DL, Scopus/Web of Science, arXiv, OpenReview, and robotics proceedings;
2. inspect source code and datasets for HUDDLE, SEER, semantic communication, and stigmergic SLAM;
3. obtain independent review of the threat model and safety oracle;
4. freeze a causal comparison protocol;
5. obtain separate explicit authorization for provider/model costs.

No model calls, physical actuation, or external reviewer contact were performed.

## Sources
- HUDDLE, arXiv:2611.39127: https://arxiv.org/abs/2611.39127
- Task-Oriented Semantic Communication for IoT-Enabled Robot Swarms, Sensors 2026: https://www.mdpi.com/1424-8220/26/23/7457
- Stigmergic cooperative SLAM, DOI 10.1177/17298806261432728: https://journals.sagepub.com/doi/full/10.1177/17298806261432728
- ForesightSafety-VLA, arXiv:2606.27079: https://arxiv.org/abs/2606.27079
- Vision-Language-Action Safety survey, arXiv:2604.23775: https://arxiv.org/abs/2604.23775
- Cooperative Perception for Multi-Robot Systems survey, DOI 10.1007/s10846-026-02404-x: https://link.springer.com/article/10.1007/s10846-026-02404-x
- SEER, arXiv:2611.30310: https://arxiv.org/abs/2611.30310
- Implicit Semantic Control Manifolds, DOI 10.1007/s10514-026-10265-4: https://link.springer.com/article/10.1007/s10514-026-10265-4
- Jagla et al., phosphorescent trails, DOI 10.1007/s10514-026-10261-8: https://link.springer.com/article/10.1007/s10514-026-10261-8
- Stigmergy systematic review, DOI 10.3390/s26134227: https://doi.org/10.3390/s26134227
- Salman et al., Automatic design of stigmergy-based behaviours, DOI 10.1038/s44172-024-00175-7: https://pmc.ncbi.nlm.nih.gov/articles/PMC10956014/
- Phormica, DOI 10.3389/frobt.2020.591402: https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.591402/full
