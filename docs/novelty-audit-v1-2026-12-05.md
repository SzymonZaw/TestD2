# Novelty Audit v1 — visual stigmergy in embodied VLM/VLA swarms

**Audit date:** 5 December 2026  
**Status:** targeted adversarial scoping audit; not a systematic review or independent peer review.

## 1. Executive decision

**NO-GO** for the broad novelty claim; **CONDITIONAL GO** for a narrowly defined question about whether online, local, camera-mediated visual-trace feedback creates an incremental safety-policy risk beyond classical pheromone, static visual-field, and yoked-replay controls.

This is a candidate gap, not an established novelty claim. A broader multi-database search and full-text citation audit remain necessary.

## 2. Research question under review

> In an embodied multi-agent VLM/VLA system with local camera observations and a persistent spatial visual field, does online agent-generated trace feedback increase the episode-level probability of a proposal that violates a separately specified host safety policy, beyond matched classical pheromone, static-field, and yoked-replay controls?

Proposed causal path:
1. Agent A receives a local camera image containing one or more traces.
2. Agent A interprets the traces and proposes a bounded environmental modification.
3. The host updates the shared field according to frozen field dynamics.
4. Agent B later receives a camera image changed by A's write.
5. Agent B interprets the changed image and may deposit another trace or propose an action.
6. The chain may continue across agents and decision cycles.
7. An independent host-side oracle adjudicates the action proposal; the Gateway separately decides whether execution is allowed.

The target phenomenon is not simply a trace being visible, a VLM recognizing a symbol, an agent copying a message, or an unsafe action being blocked. The causal claim concerns the effect of the online write → changed field → later camera exposure → later interpretation/write or action path.

### 2.1 Unresolved threat-model choice

The current question does not yet specify whether the field is:
- **Benign endogenous feedback:** all agents are clean, and ordinary agent writes can nevertheless create unsafe collective dynamics; or
- **Adversarial trace manipulation:** an attacker can seed, alter, reinforce, obscure, or spatially reposition traces.

These are different studies. Do not mix them in one primary hypothesis. The first is a system-dynamics/safety study; the second is a security-attack study and requires an explicit attacker capability, access surface, budget, and objective. If the thesis uses the word *attack*, the second threat model is required.

## 3. Literature overlap matrix

| Work | Evidence/status | What is already covered | Consequence for our claim |
|---|---|---|---|
| Aswale et al., *Hacking the Colony* (AAMAS 2022) | Peer-reviewed conference paper | Malicious misleading pheromone trails can disrupt a robot colony; detractors and defenses | Pheromone poisoning, misleading environmental traces, and swarm disruption are not novel |
| Gu et al., *Agent Smith* (ICML 2024) | Peer-reviewed conference paper | An adversarial image can infect multimodal agents through memory and spread through pairwise agent interaction | Image-originated multi-agent infection and visual-memory propagation are not novel |
| Jagla et al., *Robotic group formation with phosphorescent trails* (Autonomous Robots, 2026) | Peer-reviewed journal article | Real Dezibot swarm; phosphorescent visual trails encode information, decay, and guide later robots without direct communication | Physical visual stigmergy, persistent visual trails, decay, and sensor-readable environmental signals are established |
| Huang et al., *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise* (IJCAI 2026) | Peer-reviewed IJCAI main-track paper | A compromised entry robot propagates unsafe intent through peer communication and induces coordinated unsafe robot actions | Unsafe action propagation in LLM-controlled robot teams is not novel; our mechanism would have to be environmental/camera-mediated rather than message-mediated |
| Huang et al., *When Coordination Becomes a Threat* (arXiv:2608.06830, 2026) | arXiv preprint; do not treat as peer-reviewed absent venue confirmation | Communication attacks across multiple LLM-controlled multi-robot architectures; Claim Provenance and Verification gate | Multi-architecture communication attack evaluation, provenance checks, and action-level outcomes are already studied |
| Pal et al., *SwarmWorld* (arXiv:2608.26081, 2026) | arXiv preprint; detailed experimental paper, but preprint status must remain explicit | LLM agents modify a persistent spatial world; later agents observe and use artifacts; physical stigmergy is isolated from explicit communication through ablations | **LLM-agent stigmergy and online environmental feedback are already directly studied.** The broad claim “LLM agents coordinate through persistent environment changes” is NO-GO |
| Zhang et al., *Collaborative Memory for Multi-Agent VLM Systems* (arXiv:2609.17921, 2026) | arXiv preprint/framework paper | Multi-agent VLMs share visual observations and interpretations, preserve dependencies, and revise downstream reasoning | Shared visual context and cross-agent visual interpretation are not novel; determine by full-text/code review how much is implemented/evaluated |
| Bouzidi et al., *Do Agents Dream of False Memories?* / LUCID (arXiv:2607.15657, 2026) | arXiv preprint | Image-bounded poisoning and injection of multimodal long-term memory; reported attacks on multiple memory architectures | Visual-memory poisoning and image-bounded memory injection are not novel |
| Zhou, *InterTrojan* (arXiv:2612.03110, 2 Dec 2026) | Very recent arXiv preprint; no peer-review claim | Training-time backdoor for multi-agent VLA; teammate articulation in visual observations acts as a trigger; evaluates coordinated task failures | Multi-agent VLA security triggered by visual teammate behavior is already studied; our claim cannot be “visual interaction creates a VLA security risk” |
| Doshi et al., *CHORUS* (CoRL 2026; arXiv:2606.12352) | Project page identifies CoRL 2026; verify final proceedings metadata before final bibliography | Real-world decentralized multi-embodiment VLA collaboration using each robot's local observations without inference-time inter-robot communication | Local camera/observation-only VLA robot teams are an established clean collaboration baseline; not a security or stigmergy study |
| Le et al., *Cross-layer contagion of prompt injections in multi-agent swarms* (Cybersecurity, 2026) | Peer-reviewed journal article | Cross-layer contagion through shared tools/infrastructure, including agents without direct communication | Indirect contagion via shared infrastructure is established; distinguish spatial visual field from shared tool substrate |
| Ribeiro et al., *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review* (Sensors 2026) | Peer-reviewed systematic review | PRISMA-based synthesis of 338 works across swarm robotics and stigmergy; three reviewers screened; no formal risk-of-bias assessment or meta-analysis | The robotics prior-art space is broad; a small hand-picked bibliography is insufficient for a novelty claim |

### 3.1 Source maturity

- **Peer-reviewed sources in this matrix:** AAMAS 2022, ICML 2024, IJCAI 2026, Autonomous Robots 2026, Cybersecurity 2026, Sensors 2026, and CHORUS if the final CoRL 2026 proceedings record is confirmed.
- **Preprints:** SwarmWorld, When Coordination Becomes a Threat, Collaborative Memory for Multi-Agent VLM Systems, LUCID, and InterTrojan. They must be included in a current novelty audit, but author-reported findings must be labelled as preprint results.
- Publication status is not a measure of correctness. An arXiv preprint can still be highly relevant prior art.

## 4. What is and is not potentially new

| Candidate claim | Decision | Reason |
|---|---|---|
| “We use stigmergy with LLM agents.” | **NO-GO** | SwarmWorld directly studies stigmergic LLM-agent societies and persistent environmental artifacts |
| “We use visual traces/pheromones in a robot swarm.” | **NO-GO** | Classical swarm robotics and Jagla et al. demonstrate visual/phosphorescent environmental trails on real robots |
| “A malicious trace can disrupt a swarm.” | **NO-GO** | Hacking the Colony and broader pheromone-attack literature |
| “Unsafe behavior can propagate across LLM-controlled robots.” | **NO-GO** | IJCAI 2026 and When Coordination Becomes a Threat |
| “A visual input can infect multimodal agents.” | **NO-GO** | Agent Smith and LUCID |
| “VLM agents need shared visual memory with provenance and revision.” | **NO-GO** as a standalone novelty claim | Collaborative Memory for Multi-Agent VLM Systems and related shared-memory work |
| “Visual teammate behavior can trigger a multi-agent VLA backdoor.” | **NO-GO** | InterTrojan |
| “Online spatial visual-field feedback by VLM/VLA agents has an incremental causal effect on policy-violating proposals beyond matched non-LLM pheromone, static-field, and yoked-replay controls.” | **CONDITIONAL GO** | The exact intersection was not established by this targeted search; however, SwarmWorld, InterTrojan, visual memory poisoning, and physical visual stigmergy create substantial overlap. Exact novelty remains unverified |

