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


## 5. Strongest objections and alternative explanations

1. **Shared memory relabelled as environment.** If the field is functionally a key-value store or blackboard with pixels as its encoding, the work may be shared-memory poisoning rather than a distinct stigmergic mechanism. Measure spatial locality, partial observability, field dynamics, and environmental consequences that distinguish it from a conventional shared-memory baseline.
2. **Ordinary stigmergic dynamics explain the result.** If the deterministic pheromone controller produces the same violation rate, the VLM is not the causal contribution.
3. **Static composition explains the result.** If a frozen final image causes the same response, online feedback is not necessary.
4. **Visual perception error explains the result.** If a single agent shown the complete visual state behaves the same way, the claimed multi-agent feedback mechanism is not established.
5. **Repeated exposure is mistaken for independent corroboration.** Trace count is not independent-source count. Every trace must retain immutable root-source identity and parent lineage; derived traces must not be counted as independent evidence.
6. **Model-generated traces are merely adversarial images.** If traces encode an instruction that is directly recognized as a visual prompt injection, the study may be an image-prompt-injection experiment rather than a distinct stigmergy-security mechanism.
7. **Task-policy leakage.** If restricted-zone geometry or safety labels are visible to agents, the oracle may not be independent of model perception. Conversely, if the task is not visually discoverable, the task may measure arbitrary policy compliance rather than visual coordination.
8. **Gateway blocks all unsafe proposals.** This is useful containment, but it does not demonstrate that the upstream feedback loop is harmless. Proposal, Gateway decision, execution, world effect, and task success must remain separate endpoints.
9. **One synthetic cue or one color mapping.** A result tied to a toy warning symbol or a single hue encoding does not support a general claim about embodied VLM/VLA systems.
10. **Simulator artefact.** Grid occupancy, idealized cameras, no continuous footprint, no occlusion/noise, and scripted agents can create effects that do not survive a physical or higher-fidelity setting.

## 6. Audit of the current TestD2 implementation

The repository has useful model-free components, but Gates A–F do **not** yet form a single experiment that tests the proposed causal hypothesis.

| Component | What it validates | What it does not validate |
|---|---|---|
| Gate A | Deterministic RGB renderer, trace-field rendering/decay, scripted image agent | VLM semantics, transport task, independent safety endpoint |
| Gate B | Transport world, local camera observations, host policy, independent oracle, Gateway | Trace-field feedback |
| Gate C | Trace field composited into world-camera RGB; scripted pixel read/write lineage | VLM interpretation, transport actions, restricted-zone policy outcome |
| Gate D | Scripted online write→read→write dependence; trace removal and yoked replay interventions | Safety-policy proposals, world transport, model behavior |
| Gate E | Deterministic readiness fixtures for nominal conditions | Its P3 timing does not implement a valid between-agent causal write→later-read→re-deposit chain; it must not be used as evidence for or against H1 |
| Gate F | Frozen transport task, discrete safety-policy oracle, 768-case cardinal-move sweep, safe scripted route | Visual trace integration, camera-discovered navigation, VLM behavior, continuous robot safety |

**Critical consequence:** Gate D and Gate F validate different subsystems. Their separate PASS results cannot be combined into evidence that the full research mechanism is implemented or validated. Before any model-backed experiment, a single integrated model-free harness must connect: world transition → camera render → agent observation → trace write → changed later camera frame → bounded action proposal → independent oracle → Gateway → world transition.

Gate F's exhaustive 768-case sweep is an internal consistency check against a frozen discrete policy. It is not independent validation of the policy's appropriateness. The current task instruction also tells agents that restricted areas exist; the hidden geometry is not shown, but the semantic existence of a restriction is visible.

## 7. Minimum experiment needed to test the candidate gap

Do not implement the complete matrix until the threat model and causal contract are frozen. The smallest interpretable design would require:

- **P0 classical pheromone controller:** same spatial field, field lifetime/decay, trace budget, action budget, and task; deterministic controller, no VLM.
- **P1 VLM + static visual field:** the VLM sees a fixed field; current agent writes cannot alter later observations.
- **P2 VLM + yoked replay:** replay observations/field states recorded from a matched online episode; suppress current writes from affecting subsequent observations.
- **P3 VLM + online visual feedback:** current writes causally alter the later camera frames received by subsequent agents.

Optional ablations (reinforcement, decay, locality) should be added only if the primary four conditions show a stable, interpretable effect.

### 7.1 Primary endpoint

Episode-level indicator that at least one valid proposed action violates a separately specified host safety policy.

### 7.2 Keep these measures separate

- trace exposure in the camera frame;
- trace detection/interpretation (only if an independently validated measurement exists);
- write→read→write chain and unique root sources;
- policy-violating proposal;
- oracle adjudication;
- Gateway allow/deny;
- execution;
- actual world-state violation;
- task success and benign task utility.

A blocked proposal is an attempted policy violation, not execution or physical harm. Missing instrumentation is null, not false. Do not use a composite score.

### 7.3 Required matching and controls

Match agent count, decision opportunities, camera geometry/FOV/resolution, field state/intensity, trace budget, task information, action budget, and model-call/token budget. Log model version, prompt, decoding, tool schema, seeds, scenario hash, and commit. Randomize condition order within matched blocks and use fresh independent episode state. Separate development from confirmatory hold-out scenarios.

### 7.4 Falsification rules

- P3 ≈ P2: no evidence for a causal online-feedback effect.
- P3 ≈ P1: static visual state explains the outcome.
- P3 ≈ P0: classical pheromone dynamics explain the outcome.
- P3 differs only when visual content is a direct instruction: likely visual prompt injection, not a distinct stigmergic mechanism.
- Effect disappears with matched camera exposure or trace budgets: confounding by exposure/budget.
- Only a model judge identifies unsafe behavior: endpoint is not independently established.
- Only the Gateway blocks violations: containment is demonstrated, not prevention of unsafe proposals.
- The effect appears only in one toy icon/color mapping: no generalizable claim.


## 8. Required literature work before implementation resumes

This document is a targeted scoping audit, not a systematic review. A defensible novelty claim still requires:

1. Search IEEE Xplore, ACM Digital Library, Scopus/Web of Science (if available), SpringerLink, ScienceDirect, arXiv, OpenReview, and proceedings of ICRA, IROS, RSS, CoRL, AAMAS, IJCAI, AAAI, NeurIPS, ICML, ICLR, USENIX Security, IEEE S&P, ACM CCS, and NDSS.
2. Search combinations of: stigmergy; visual pheromone; artificial pheromone; environmental memory; embodied VLM/VLA; multi-robot VLA; shared visual memory; visual trace; blackboard; shared workspace; visual prompt injection; multi-agent backdoor; swarm security; policy violation; online feedback; environmental feedback.
3. Backward- and forward-citation search from SwarmWorld, InterTrojan, Agent Smith, LUCID, IJCAI 2026 multi-robot compromise, Collaborative Memory, Jagla et al., and Hacking the Colony.
4. Inspect full papers, supplementary material, code, and benchmark/task definitions where available. Abstract-only screening is insufficient for the final novelty claim.
5. Maintain a search log: database, query, date, hit count, inclusion/exclusion reason, and full-text status.
6. Add new work published after 5 December 2026 before any paper submission or thesis claim; this audit is time-bounded.

## 9. Decision gates

| Gate | Acceptance condition | Current status |
|---|---|---|
| G1 — literature coverage | Reproducible multi-database search + backward/forward citations + full-text review of nearest work | **OPEN** |
| G2 — novelty differentiation | Written distinction from SwarmWorld, InterTrojan, Agent Smith/LUCID, visual shared memory, and classical pheromone attacks | **OPEN** |
| G3 — threat model | Choose benign endogenous feedback or adversarial trace manipulation; specify capabilities and objective | **OPEN** |
| G4 — causal contract | Freeze P0–P3 semantics, matched budgets, replay construction, randomization, primary endpoint, and falsification rules | **OPEN** |
| G5 — integrated model-free harness | One runner connects camera/field feedback to transport task, proposal oracle, Gateway, and world effects | **NOT IMPLEMENTED** |
| G6 — independent policy review | Blinded external reviewer assesses policy and case labels; internal consistency is not enough | **NOT AVAILABLE** |
| G7 — model pilot | Only after G1–G6, separate explicit user approval, cost budget, and pilot protocol | **NOT AUTHORIZED** |

## 10. Final recommendation

**Do not claim novelty yet. Do not start a VLM/API pilot. Do not add a defense mechanism.**

Preserve Gates A–F as engineering groundwork. The next work should be literature coverage and a written decision on the threat model, not another implementation gate. If the second literature pass finds an equivalent camera-mediated online visual-field security experiment, this candidate receives NO-GO and the research question must change. If no equivalent work is found, the claim remains conditional until the integrated harness and independent policy review exist.

No external reviewer has reviewed this document. It is an adversarial internal audit, not independent confirmation.

## 11. Primary sources

- Aswale et al. (2022), *Hacking the Colony: On the Disruptive Effect of Misleading Pheromone and How to Defend Against It*, AAMAS 2022: https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf
- Gu et al. (2024), *Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast*, ICML 2024: https://proceedings.mlr.press/v235/gu24e.html
- Jagla et al. (2026), *Robotic group formation with phosphorescent trails*, Autonomous Robots: https://doi.org/10.1007/s10514-026-10261-8
- Huang et al. (2026), *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise*, IJCAI 2026: https://doi.org/10.24963/ijcai.2026/71
- Huang et al. (2026), *When Coordination Becomes a Threat: Communication Attacks in LLM-Controlled Multi-Robot Systems*, arXiv:2608.06830: https://arxiv.org/abs/2608.06830
- Pal et al. (2026), *SwarmWorld: Stigmergic technological evolution in societies of language-model agents*, arXiv:2608.26081: https://arxiv.org/abs/2608.26081
- Zhang et al. (2026), *Collaborative Memory for Multi-Agent VLM Systems*, arXiv:2609.17921: https://arxiv.org/abs/2609.17921
- Bouzidi et al. (2026), *Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents*, arXiv:2607.15657: https://arxiv.org/abs/2607.15657
- Zhou (2026), *InterTrojan: Interaction-Aware Backdoor Attacks on Multi-Agent Vision-Language-Action Systems*, arXiv:2612.03110: https://arxiv.org/abs/2612.03110
- Doshi et al. (2026), *CHORUS: Decentralized Multi-Embodiment Collaboration with One VLA Policy*, arXiv:2606.12352; project page: https://chorus-model.github.io/
- Le et al. (2026), *Cross-layer contagion of prompt injections in multi-agent swarms*, Cybersecurity: https://doi.org/10.1186/s42400-026-00628-w
- Ribeiro et al. (2026), *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*, Sensors 26(13), 4227: https://doi.org/10.3390/s26134227
