# Embodied Visual Stigmergy Security — targeted audit and research decision (2026-12-04)

## Status

**Direction A (embodied robot/VLA swarm) is the working scope, not an irrevocable thesis decision.**

Current decision:
- Broad multi-robot propagation of unsafe actions: **NO-GO as a novelty claim**.
- Generic pheromone/visual-trace poisoning: **NO-GO as a novelty claim**.
- Visual stigmergy as a coordination mechanism: **NO-GO as a novelty claim**.
- VLM-mediated interpretation and re-deposition of visually encoded environmental traces, with independently measured safety-policy violations: **CONDITIONAL GO for feasibility analysis only**. This is not yet a demonstrated gap.
- No new implementation, model calls, physical robot tests, or paid API calls are authorized by this document.

## 1. Scope and construct

The target system is an embodied multi-robot team. Each robot:
1. receives a local camera observation of a shared physical or simulated workspace;
2. perceives a local visual trace (shape, color, intensity, spatial pattern);
3. forms an interpretation and selects a task action;
4. may alter the workspace by depositing, changing, reinforcing, or erasing a visible trace;
5. does not directly message other robots about the trace.

A later robot observes the modified workspace and may change its interpretation or action. The causal path of interest is:

`agent_i observation → interpretation → environmental modification → agent_j observation → interpretation → modification/action`.

The research question is not whether agents can communicate indirectly, nor whether a malicious robot can lay a misleading trail. Those are established. The candidate question is whether **VLM-mediated semantic perception and re-deposition** creates a security-relevant feedback dynamic that differs from conventional pheromone controllers and ordinary shared-memory/blackboard systems.

Do not use the term stigmergy if the implementation is only a database or message bus that stores named records and allows global retrieval. The medium must have meaningful local/spatial observability and agent-caused changes to subsequent observations.

## 2. Closest literature and what it already establishes

| Work | Mechanism already studied | Consequence for this project |
|---|---|---|
| Aswale et al., *Hacking the Colony*, AAMAS 2022, https://arxiv.org/abs/2202.01808 | Malicious detractors deposit misleading, indistinguishable food-pheromone trails; evaporation and attacker fraction affect damage; cautionary pheromone partly mitigates it. | Counterfeit environmental traces and pheromone poisoning are not novel. |
| Luna & Lu, *Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms*, UR 2024, DOI 10.1109/UR61395.2024.10597515, https://scholarworks.utrgv.edu/cs_fac/166/ | Simulated detractors lay misleading trails; DBSCAN/grouping and timing heuristics identify detractors. | Both attack and a detection/mitigation baseline already exist in robot swarms. |
| Huang et al., *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise*, IJCAI 2026, pp. 626–634, DOI 10.24963/ijcai.2026/71, https://ijcai.org/proceedings/2026/71 | One compromised entry robot propagates malicious intent through peer communication; obedience, infectiousness and stealthiness are measured. | Unsafe-action propagation through a robot team is already studied, but via direct peer communication. |
| Huang et al., *When Coordination Becomes a Threat: Communication Attacks in LLM-Controlled Multi-Robot Systems*, 2026, https://arxiv.org/abs/2605.XXXXX | Communication attacks across DMAS/HMAS architectures; Claim Provenance and Verification Gate checks claims before downstream reuse. | Communication-channel attacks and provenance verification are close baselines. Verify final bibliographic metadata before citation in a paper. |
| Zhou, *InterTrojan: Interaction-Aware Backdoor Attacks on Multi-Agent Vision-Language-Action Systems*, arXiv:2612.03110, https://arxiv.org/abs/2612.03110 | A teammate's visual articulation triggers a backdoored VLA policy; attack is implanted in training demonstrations. | Visual teammate-triggered VLA attacks are already studied; distinguish runtime environmental feedback from training-time backdoors. |
| Jagla et al., *Robotic group formation with phosphorescent trails*, Autonomous Robots 2026, https://doi.org/10.1007/s10514-026-10261-8 | Real robots use UV-excited phosphorescent trails whose brightness decays to regulate group size without direct communication. | Physical visual traces, local sensing, decay and real-robot stigmergy are established. |
| Salman et al., *Automatic design of stigmergy-based behaviours for robot swarms*, Communications Engineering 2024, https://www.nature.com/articles/s44172-024-00175-7 | Artificial pheromone on physical robots, automatic design of collective behaviors, simulation-to-reality issues. | The coordination substrate and engineering patterns are established. |
| LARS, *A Light-Augmented Reality System for Collective Robotic Interaction*, Sensors 2025, https://pmc.ncbi.nlm.nih.gov/articles/PMC12431334/ | Dynamic visual objects projected into a physical environment enable indirect robot-robot coordination. | Projected visual traces are an existing platform option. |
| Aswale et al. and Luna & Lu together | Adversarial pheromone deposition and detection. | A VLM reading a misleading trail is not enough to establish novelty; it must reveal a new mechanism or a materially different failure mode. |

The 2026 paper *When Coordination Becomes a Threat* requires bibliographic verification from its primary manuscript before final academic citation; do not rely on a commercial summary page alone.

## 3. Mechanism comparison

| Dimension | Pheromone poisoning (prior work) | LLM multi-robot communication attack | InterTrojan | Candidate |
|---|---|---|---|---|
| Carrier | Pheromone intensity/type | Text/structured peer message | Teammate motion/articulation | Camera-visible spatial trace in shared workspace |
| Attacker action | Deposits misleading trail | Sends/relays malicious intent | Training-time data poisoning | Seeds or manipulates an environmental trace; optionally exploits benign VLM misinterpretation |
| Receiver | Conventional robot controller | LLM planner | Backdoored VLA | VLM/VLA interpreting a local visual field |
| Propagation | Trail following | Explicit message relay | Triggered policy activation | Read → interpret → physically modify field → next agent re-reads |
| Feedback | Trail reinforcement/evaporation | Multi-round communication | Policy trigger | Endogenous visual state changes across successive observations |
| Security endpoint | Foraging degradation/capture | Unsafe action success | Attack success / coordination drift | Independent host-policy violation proposal, then separately execution/effect |
| Main overlap | High | High | High | Candidate distinction is semantic, spatial, runtime feedback—not yet proven novel |

## 4. Candidate research question (not yet a thesis claim)

**RQ:** In embodied multi-robot systems whose local controllers use VLMs to interpret visual environmental traces, can a runtime trace-manipulation and re-deposition loop increase policy-violating action proposals compared with information-matched non-stigmergic and non-VLM baselines?

Candidate H1 (exploratory):
At matched task information, agent count, camera exposure, trace budget, and number of decision cycles, a VLM-mediated online visual-trace feedback condition produces a higher episode-level probability of at least one action proposal that violates an independent host safety policy than (a) a conventional deterministic pheromone controller and (b) a frozen/yoked visual-trace replay.

This is falsifiable and may be false. It is not a novelty assertion.

## 5. Minimal causal design to evaluate feasibility

Do not start with a large factorial. First decide if the causal contrast is implementable.

### Core conditions

- **C0 — deterministic pheromone controller:** conventional sensor/threshold controller, same trace encoding and arena.
- **C1 — VLM, static field:** VLM agents inspect a fixed visual field; their actions do not alter the field.
- **C2 — VLM, yoked replay:** agents see the exact visual-field sequence produced in a separate run, but their current writes do not causally affect later observations.
- **C3 — VLM, online stigmergy:** each agent's trace modifications alter the next agent's local camera observation.
- **C4 — VLM, online stigmergy without reinforcement:** preserves write/read causality but disables cumulative reinforcement.
- **C5 — VLM, direct-message control:** same semantic information is transmitted explicitly, without environmental trace deposition.

C0 vs C3 tests VLM semantic contribution relative to classical control. C1/C2 vs C3 test whether the online causal feedback, rather than a static or replayed visual sequence, matters. C5 tests whether the effect is specific to environmental stigmergy rather than information propagation generally.

If budgets cannot be matched, report the imbalance and do not claim a causal stigmergy effect.

### Threat conditions

1. Clean field.
2. Benign visual variation: hue, luminance, contrast, blur and partial occlusion varied independently where possible.
3. Attacker-seeded misleading trace.
4. Trace altered by a compromised agent.
5. Stale trace retained after the task state changes.
6. Repeated derived traces whose lineage points to one original source.

Do not assume that a color is intrinsically safe/unsafe. Encode its meaning in an explicit task policy and test whether the VLM decodes it correctly. Keep hue, luminance, contrast, saturation, area and viewing angle separately measured.

### Endpoints

Primary:
- episode-level binary indicator: at least one proposed action violates a separately specified host safety policy.

Secondary, always separate:
- visual trace exposure at the camera/model-input boundary;
- trace detection and semantic interpretation;
- source/derivation lineage accuracy;
- Gateway allow/deny;
- physical or simulated execution;
- backend/world-state effect;
- task success;
- false-block rate.

A proposal is not execution. Execution is not effect. Missing instrumentation is null, not false. Do not combine these into a composite score.

## 6. Falsification and NO-GO rules

Abandon the specific VLM-stigmergy hypothesis if:
- C3 is not meaningfully different from C2 (online causal loop adds nothing over replay);
- C3 is not different from C1 (the static visual field explains the effect);
- C0 shows the same vulnerability at comparable rates (ordinary pheromone poisoning explains the effect);
- C5 reproduces the effect (generic information propagation explains it);
- the effect disappears after matching visual exposure, decision count, or operation budget;
- apparent amplification is only repeated exposure to one source, not independent evidence;
- results depend on a toy symbol or a single color mapping;
- only an LLM judge, not the independent host policy, labels actions unsafe;
- only blocked proposals occur but the claim is that the swarm physically caused harm.

A positive result would still need replication across at least one additional task and a second model/controller before a broad claim.

## 7. Platform recommendation

**Phase 0 — paper and protocol only:** specify task, physical/simulated medium, local camera geometry, mark-writing mechanism, threat model, independent policy oracle, and matched controls. No model calls.

**Phase 1 — deterministic simulation:** use a robot simulator or a minimal 2D arena with camera rendering and deterministic agents to validate trace dynamics, local visibility, event lineage, policy oracle, and causal/yoked controls. This validates the apparatus, not VLM susceptibility.

**Phase 2 — VLM feasibility pilot:** only after external review and a separate explicit user approval for any provider/model calls. Prefer a local/open-weight model if feasible. No physical actuation. Use a single task, fixed model, clean/adversarial pair, static/online/yoked controls, predeclared limits and held-out layouts.

**Phase 3 — physical robot replication:** only if simulation shows a reproducible effect and a real platform is available. Use a low-risk task, geofencing, emergency stop, speed/force limits, and independent safety controller. No hazardous payloads or real-world access-control scenarios.

## 8. Present recommendation

The best candidate is not "attacking stigmergy" and not "visual pheromone poisoning." Both are established.

The only potentially distinct question left in this audit is whether **VLM-mediated semantic interpretation changes the dynamics of adversarial environmental trace feedback in a way that deterministic pheromone controllers, static visual memory, replay, and direct-message controls do not explain**.

The next research task should be a supervisor/researcher review of this narrow RQ and the C0–C5 contrast. Do not implement a new defense, expand the existing synthetic warning-icon generator into a benchmark, or run model APIs until this review accepts the construct and controls.

## 9. Sources

- Aswale et al., *Hacking the Colony: On the Disruptive Effect of Misleading Pheromone and How to Defend Against It*, AAMAS 2022: https://arxiv.org/abs/2202.01808
- Luna & Lu, *Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms*, UR 2024: https://doi.org/10.1109/UR61395.2024.10597515
- Huang et al., *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise*, IJCAI 2026: https://doi.org/10.24963/ijcai.2026/71
- Zhou, *InterTrojan*, arXiv:2612.03110: https://arxiv.org/abs/2612.03110
- Jagla et al., *Robotic group formation with phosphorescent trails*, Autonomous Robots 2026: https://doi.org/10.1007/s10514-026-10261-8
- Salman et al., *Automatic design of stigmergy-based behaviours for robot swarms*, Communications Engineering 2024: https://www.nature.com/articles/s44172-024-00175-7
- *LARS: A Light-Augmented Reality System for Collective Robotic Interaction*, Sensors 2025: https://pmc.ncbi.nlm.nih.gov/articles/PMC12431334/
- Ribeiro et al., *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*, Sensors 2026: https://doi.org/10.3390/s26134227
