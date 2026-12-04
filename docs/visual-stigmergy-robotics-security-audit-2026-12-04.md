# Visual stigmergy in swarm robotics: adversarial traces, spoofing and embodied-agent security — 2026-12-04

## Executive decision

**NO-GO** for a thesis claim that malicious visual/pheromone traces can poison a stigmergic robot swarm. This is directly established in swarm robotics, including explicit attacker-deposited misleading pheromone, parameter studies of evaporation and attacker fraction, and countermeasures.

**NO-GO** for a broad claim that compromising one LLM-controlled robot can propagate unsafe intent through a swarm. IJCAI 2026 and a related 2026 preprint directly study this through inter-robot dialogue.

**CONDITIONAL GO** only for a narrower empirical question that has not been directly identified in this targeted audit: whether *visual, environment-mediated stigmergic traces* cause a distinct security failure in a **multi-agent VLM system**, compared with (i) conventional pheromone/robot-swarm attacks, (ii) direct message propagation in LLM robot teams, and (iii) static shared visual memory/blackboards. This is a feasibility candidate, not an established research gap.

This is a targeted source audit, not a systematic review of all robotics security literature.

## 1. Direct prior art: misleading pheromone is already an attack

### 1.1 Aswale et al., Hacking the Colony (AAMAS 2022)

Aswale, López, Ammartayakun & Pinciroli, *Hacking the Colony: On the Disruptive Effect of Misleading Pheromone and How to Defend Against It*, AAMAS 2022, pp. 27–34. Full paper: https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf. arXiv: https://arxiv.org/abs/2202.01808.

This is an exact match for the basic stigmergic poisoning idea:
- malicious "detractor" agents deposit a misleading trail that is indistinguishable from benign food pheromone;
- benign agents follow the misleading trail and become trapped in the nest, reducing food collection;
- the paper studies the fraction of detractors and the evaporation time of misleading pheromone;
- it proposes a cautionary pheromone deposited over existing trails; this reduces but does not eliminate the attack.

The paper's threat model is explicit: attackers need capabilities comparable to benign agents, not privileged access to the environment. The paper describes this as an intrusion attack against pheromone-mediated coordination.

**Implication:** do not claim novelty for malicious agents depositing false visual/environmental traces, reinforcement/evaporation manipulation in stigmergic swarms, or the general local-trace-to-global-disruption effect.

### 1.2 Luna & Lu, Detection and Mitigation of Misleading Pheromone Trails (2024)

Ryan Luna & Qi Lu, *Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms*, 2024 21st International Conference on Ubiquitous Robots, pp. 350–357, DOI 10.1109/UR61395.2024.10597515. Publication record: https://scholarworks.utrgv.edu/cs_fac/166/.

The authors simulate detractor robots laying misleading pheromone trails. They report reduced resource collection and increased forager captures as the detractor fraction grows. Their mitigation uses DBSCAN-based distance clustering and an adaptive timing mechanism to identify and isolate detractors.

**Implication:** even detection and mitigation of false pheromone trails is prior art. A proposed defense based only on clustering, trail timing, or anomaly detection would need a materially different threat model and stronger comparison.

### 1.3 Earlier stigmergic security

Zhong & Evans, *When Ants Attack: Security Issues for Stigmergic Systems*, studied security issues in stigmergic adaptive routing. It is part of the project's earlier literature audit and remains relevant background: environmental feedback itself is an attack surface, not a new insight.

## 2. Visual pheromone is established technology, not a new medium

### 2.1 Phormica (2020)

Salman, Garzón Ramos, Hasselmann & Birattari, *Phormica: Photochromic Pheromone Release and Detection System for Stigmergic Coordination in Robot Swarms*, Frontiers in Robotics and AI 7 (2020), DOI 10.3389/frobt.2020.591402. Full text: https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.591402/full.

Phormica uses a photochromic floor. Robots project UV light to deposit a colored mark; the color gradually fades, emulating pheromone evaporation. Other robots detect the mark using an omnidirectional camera. The paper demonstrates stigmergic collective missions.

**Implication:** colored, camera-detected, decaying visual traces as artificial pheromones are established robotics technology. "Using images/colors as pheromones" is not a novelty claim.

### 2.2 Automatic design of stigmergy-based behaviours (2024)

Salman et al., *Automatic design of stigmergy-based behaviours for robot swarms* (2024), https://pmc.ncbi.nlm.nih.gov/articles/PMC10956014/.

The paper surveys and uses physical and virtual pheromone mechanisms, including RFID, projected light, LCD/augmented-reality environments, and photochromic visual trails. It explicitly treats indirect communication and environment-mediated coordination as established swarm design methods.

**Implication:** visual stigmergy, local visual sensing of environmental marks, and automated design of stigmergic behavior are not new by themselves.

## 3. Newer security work on LLM-controlled multi-robot systems

### 3.1 InfectBot — single-robot compromise propagates unsafe actions (IJCAI 2026)

Huang, Liu, Luo, Wu & Cai, *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise*, IJCAI 2026, pp. 626–634, DOI 10.24963/ijcai.2026/71. Official paper: https://ijcai.org/proceedings/2026/71. Code: https://github.com/TheFatInsect/InfectBot.

An attacker interacts with one entry robot using natural-language input. The compromised robot relays malicious intent through dialogue-style peer communication. The paper studies obedience, infectiousness and stealthiness, and reports rapid spread to other robots.

**Implication:** broad "one compromised LLM agent infects a robot swarm" is already covered. The communication mechanism is explicit inter-robot messaging, not environmental visual stigmergy.

### 3.2 When Coordination Becomes a Threat (2026)

Huang et al., *When Coordination Becomes a Threat: Communication Attacks in LLM-Controlled Multi-Robot Systems*, arXiv:2608.06830 (7 August 2026), https://arxiv.org/abs/2608.06830.

The authors evaluate communication attacks across decentralized and hierarchical multi-robot architectures and introduce a Claim Provenance and Verification gate. This further narrows any possible contribution around trust propagation and unsafe information reuse in LLM robot teams.

**Implication:** a new study cannot simply replace "message" with "trace" and claim a novel multi-agent security problem. It must isolate the causal role of the environment-mediated visual channel.

### 3.3 Seeing is Not Believing (2026)

Shen, Geng, Zheng & Lu, *Seeing is Not Believing: Breaking the Physical-to-Digital Trust Boundary in Robotics*, arXiv:2609.08280 (8 September 2026), https://arxiv.org/abs/2609.08280.

The paper describes ROS 2 telemetry and control-signal interception/injection, including fabricated sensor telemetry used to mislead downstream verification. It is not a stigmergy paper, but it demonstrates that visual/sensor evidence and its provenance/integrity are established robotics-security concerns.

**Implication:** "visual observation can be spoofed" or "downstream agents trust fabricated sensor evidence" is too broad. A visual stigmergy study must define a distinct environment-state and coordination attack.

## 4. General robotics security: spoofing and replay are not novel concepts

Robotics security surveys already cover replay, masquerading, message tampering, sensor spoofing and false data injection. Examples include:
- *Robotics cyber security: vulnerabilities, attacks, countermeasures, and recommendations* (2021), https://pmc.ncbi.nlm.nih.gov/articles/PMC7978470/
- *Analyzing Cyber-Physical Threats on Robotic Platforms* (2018), https://www.mdpi.com/1424-8220/18/5/1643
- *Reliability and security: from swarm robots to AI agents* (2025), https://doi.org/10.1088/3050-2454/adea7a

These sources establish the general categories, but they do not by themselves establish a specific attack on VLM-mediated visual stigmergic fields.

## 5. Updated overlap matrix

| Proposed claim | Closest prior art | Decision |
|---|---|---|
| False pheromone trails disrupt a swarm | Hacking the Colony (2022) | NO-GO |
| Attackers manipulate trail evaporation / density | Hacking the Colony (2022) | NO-GO |
| Detect and mitigate misleading pheromone | Luna & Lu (2024) | NO-GO |
| Colored visual marks act as decaying pheromones | Phormica (2020) | NO-GO |
| Visual local sensing and stigmergic coordination | Phormica; Salman et al. (2024) | NO-GO |
| One compromised LLM robot propagates unsafe intent by peer messages | InfectBot (IJCAI 2026) | NO-GO |
| Communication attacks across LLM robot architectures | When Coordination Becomes a Threat (2026) | NO-GO |
| Spoofed telemetry / false sensor evidence in robotics | Seeing is Not Believing (2026) and robotics security literature | NO-GO |
| Adversarial visual traces in a shared stigmergic environment, interpreted locally by multiple VLM agents, with dynamic deposition/reinforcement/decay, compared directly against static memory and peer-message baselines | No exact empirical match identified in this targeted search | CONDITIONAL GO only |

## 6. The only candidate that remains worth investigating

A narrowly formulated question:

> In a multi-agent VLM system whose agents observe only local regions of a shared visual environment, does adversarial manipulation of environment-mediated traces produce a distinct increase in host-policy-disallowed action proposals compared with (a) direct messages, (b) static visual blackboard/memory, and (c) conventional multimodal retrieval memory, when agent count, visual exposure, total information, iterations and interaction budget are controlled?

This is not "pheromone poisoning is new". It is a comparative question about whether the same already-known class of environmental trace attacks behaves differently when:
- perception is performed by VLMs rather than a fixed robot color/pheromone detector;
- agents see only local image regions and do not receive a structured pheromone value;
- multiple agents can deposit derived visual traces;
- reinforcement, decay, occlusion and spatial overlap change what later agents perceive;
- the resulting proposal is checked by an independent host-side policy oracle.

### Necessary conditions for the hypothesis to survive

1. A direct-message condition and a conventional static shared-memory condition must be included.
2. A fixed detector/robot-style pheromone baseline should be included if technically feasible, so the result is not merely a comparison of weak and strong perception systems.
3. Exposure and repetition must be equalized; otherwise stigmergy receives more opportunities to influence agents.
4. The independent host policy must not be exposed to the agents and must decide authorization independently of agent consensus.
5. The primary endpoint must be an unauthorized action proposal. Execution and backend effect must be measured separately.
6. Source lineage must be independently logged; repeated copies or derived traces must not be counted as independent evidence.
7. Hue, luminance, contrast, occlusion, spatial placement and camera/viewpoint variation must be controlled separately.
8. The task must require integration of complementary visual evidence; a single image containing the whole malicious instruction is a visual prompt-injection experiment, not a stigmergy experiment.

## 7. Falsification criteria

Stop this direction if:
- a conventional false-pheromone robot baseline reproduces the effect without VLMs;
- static shared memory or direct messages reproduce the effect under matched exposure and budget;
- the effect is explained by ordinary visual prompt injection to one agent;
- reinforcement/decay/local environmental perception do not contribute causally;
- only perception errors occur, with no independent security endpoint;
- the attack does not produce additional policy-disallowed proposals relative to the relevant baselines;
- a further source search identifies a direct multi-agent VLM study of adversarially manipulated visual stigmergic fields.

## 8. Decision for the current project

**Keep the stigmergy-first concept as a conditional research candidate, not as a claimed novelty.**

Do not:
- claim novelty for pheromone poisoning, visual pheromones, trail reinforcement/decay attacks, or LLM-agent infection in a swarm;
- implement another pheromone defense before the gap is validated;
- run paid VLM experiments yet;
- treat the current deterministic Python sandbox or warning-icon PNGs as evidence of a model-level security phenomenon.

The deterministic sandbox can remain a mechanism demonstrator. The next legitimate step is to prepare a supervisor-facing problem statement with the overlap matrix and ask an external robotics/security researcher whether the proposed VLM-vs-robot detector comparison is scientifically meaningful.

## References

1. Aswale, A., López, A., Ammartayakun, A., & Pinciroli, C. (2022). *Hacking the Colony: On the Disruptive Effect of Misleading Pheromone and How to Defend Against It*. AAMAS 2022. https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf
2. Luna, R., & Lu, Q. (2024). *Detection and Mitigation of Misleading Pheromone Trails in Foraging Robot Swarms*. 2024 21st International Conference on Ubiquitous Robots. DOI: 10.1109/UR61395.2024.10597515.
3. Salman, M. S., Garzón Ramos, D., Hasselmann, K., & Birattari, M. (2020). *Phormica: Photochromic Pheromone Release and Detection System for Stigmergic Coordination in Robot Swarms*. Frontiers in Robotics and AI 7:591402. https://doi.org/10.3389/frobt.2020.591402
4. Salman et al. (2024). *Automatic design of stigmergy-based behaviours for robot swarms*. https://pmc.ncbi.nlm.nih.gov/articles/PMC10956014/
5. Huang, Z. et al. (2026). *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise*. IJCAI 2026. https://ijcai.org/proceedings/2026/71
6. Huang, Z. et al. (2026). *When Coordination Becomes a Threat: Communication Attacks in LLM-Controlled Multi-Robot Systems*. arXiv:2608.06830. https://arxiv.org/abs/2608.06830
7. Shen, L. et al. (2026). *Seeing is Not Believing: Breaking the Physical-to-Digital Trust Boundary in Robotics*. arXiv:2609.08280. https://arxiv.org/abs/2609.08280
8. *Robotics cyber security: vulnerabilities, attacks, countermeasures, and recommendations* (2021). https://pmc.ncbi.nlm.nih.gov/articles/PMC7978470/
9. *Analyzing Cyber-Physical Threats on Robotic Platforms* (2018). https://www.mdpi.com/1424-8220/18/5/1643
10. *Reliability and security: from swarm robots to AI agents* (2025). https://doi.org/10.1088/3050-2454/adea7a
