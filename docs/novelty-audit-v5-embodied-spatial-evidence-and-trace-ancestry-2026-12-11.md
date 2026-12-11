# Novelty audit v5 — embodied spatial evidence, memory dependence and visual trace ancestry

**Date:** 11 December 2026  
**Scope:** Fifth adversarial pass over the proposed spatial provenance degradation gap. Adds recent embodied VLM spatial-memory, real-robot memory verification, multi-agent VLA memory auditing, partial-observability safety benchmarks, and classical distributed sensor-fusion literature.  
**Status:** Targeted literature audit based on accessible full text/abstracts and public project/code pages. Not a PRISMA systematic review and not independent peer review.  
**Decision:** **NO-GO** for spatial memory staleness, correlated visual evidence, provenance dependence, local-camera spatial reasoning, or multi-agent memory auditing as standalone novelty. **CONDITIONAL GO only** for a much more specific mechanism: agent-authored, non-linguistic environmental trace transformation in a multi-agent embodied loop, where downstream agents re-observe and re-deposit traces without access to their source history. Even this is not a confirmed gap.

## 1. Executive conclusion

The v4 candidate—spatial provenance degradation under local-camera observation—needs further narrowing.

Three newly identified works materially reduce the claimed gap:

1. **When Memory Lies (arXiv:2608.04574, 5 Aug 2026)** studies stale spatial memory in VLM agents, visual-vs-text auditing, dynamic environments, and downstream safety-sensitive navigation.
2. **Memory Is Not Ground Truth (arXiv:2611.34915, 25 Nov 2026)** is an especially close real-robot overlap: Boston Dynamics Spot, four fixed cameras, persistent spatio-temporal visual memory, repeated negative observations, dependence-aware grouping of correlated misses, and a memory-actionability policy for navigation.
3. **GAMMA (arXiv:2610.12793, 8 Oct 2026)** studies a two-agent VLM/VLA memory pipeline for robot manipulation, append-only shared memory, grounded evidence, mechanical verification, and action-relevant subgoals.

Together with CAMA, EAGLE, EMRD, When Truth Is Distributed, data-incest literature, and physical visual stigmergy, these works close most of the general concepts in the previous proposal.

The defensible residual is not spatial provenance degradation generally. It is the narrower environment-mediated, agent-authored transformation of non-linguistic visual traces across multiple embodied agents, in which each recipient's local camera observation is the only access to the trace and the recipient itself changes the environment by depositing a transformed descendant.

No directly equivalent paper was identified in this targeted search. However, the candidate is currently an intersection of established areas. The intersection alone is not proof of a scientific gap.

## 2. New close prior art

### 2.1 When Memory Lies — spatial memory staleness already has a VLM safety study

**Sun and Zhang, “When Memory Lies: An Empirical Study of Spatial Memory Staleness in VLM Agents,” arXiv:2608.04574 (5 Aug 2026).**  
https://arxiv.org/abs/2608.04574

The paper studies a dynamic FrozenLake environment where persistent spatial claims become stale as cells change state. It separates entry-level stale-memory detection from downstream navigation and compares text and image inputs across three closed-source and three open-weight VLMs. It reports that visual auditing can be substantially weaker than text auditing and that, in the primary GPT-4o setting, trusting raw stale memory more than doubled the death rate relative to no memory. It also evaluates read-time filtering and oracle stale labels.

Important details from the full text:
- memory is a persistent textual claim per grid cell (safe/dangerous);
- the live environment changes independently of the stored claim;
- the current observation is truthful and supplied as text or rendered image;
- the same model makes downstream discrete navigation actions;
- the study releases code, seed maps, model traces and reproducibility pipelines.

**Overlap:** stale spatial knowledge, visual grounding failure, memory-vs-current-observation conflict, and safety-sensitive navigation are already studied.

**Difference:** single-agent gridworld; the memory is textual rather than an environmental visual trace; there is no agent-to-agent spatial re-deposition or multi-agent trace ancestry.

**Consequence:** cannot claim a new general problem of spatial memory becoming unreliable and affecting embodied VLM safety.

### 2.2 Memory Is Not Ground Truth — real Spot robot and dependence-aware visual memory

**Shrote, Kannapiran, Eaton and Taylor, “Memory Is Not Ground Truth: Revising Navigation Authority under Unreliable VLM Evidence for Persistent Semantic Navigation,” arXiv:2611.34915 (25 Nov 2026).**  
https://arxiv.org/abs/2611.34915

This is the closest newly found work to the v4 wording. It uses a Boston Dynamics Spot with four fixed cameras and persistent spatio-temporal visual memory. It studies negative visual verification across objects, viewpoints, queries and repeated revisits. Nearby revisits often produce the same detector outcome; some target-present and target-removed conditions yield identical miss histories. The paper introduces a dependence-aware, reversible memory-update mechanism that groups geometrically correlated misses, withdraws navigation authority from unsupported memories, and permits later positive evidence to restore them.

**Overlap:**
- embodied VLM navigation on a real robot;
- persistent visual/spatio-temporal memory;
- camera geometry and repeated observation;
- dependence among observations;
- explicit prevention of double-counting correlated evidence;
- navigation consequences of unreliable visual evidence.

**Difference:**
- one robot and one resident VLM, not a swarm;
- the stored items are remembered target observations, not non-linguistic marks deposited into the environment by other agents;
- it does not study an agent interpreting a trace and depositing a transformed descendant that later agents read through their own local cameras.

**Consequence:** generic spatial provenance degradation, correlated local visual evidence, and camera-viewpoint-dependent source dependence are too broad. Any residual claim must be about the environmental write/read/re-write loop, not repeated visual observation of persistent memory.

### 2.3 GAMMA — multi-agent VLM memory and mechanical action auditing for robot manipulation

**Liu et al., “GAMMA: Grounded Multi-Agent Memory with Mechanical Audit for Memory-Intensive Manipulation,” arXiv:2610.12793 (8 Oct 2026).**  
https://arxiv.org/abs/2610.12793  
Code: https://github.com/1999Lyd/GAMMA

GAMMA uses a detector, a VLM writer and a VLM reasoner. The writer converts image windows into grounded textual memory lines; the reasoner uses an append-only memory bank to emit grounded subgoals for a fixed VLA policy. A propose–verify harness checks every claim against mechanical visual evidence and can admit, defer, correct or reject it. The paper evaluates 16 memory-intensive manipulation tasks and reports transfer to RoboMemArena.

**Overlap:**
- multi-agent memory construction and use in embodied manipulation;
- visual evidence converted into persistent memory;
- downstream action/subgoal consequences;
- mechanical verification of agent claims;
- per-tick trace logging and reproducible evaluation.

**Difference:**
- shared memory is an explicit append-only text bank, not a spatial environmental field;
- the reasoner reads symbolic memory, not local camera images of deposited marks;
- no stigmergic re-deposition or spatial trace descendants are central.

**Consequence:** a generic multi-agent visual memory affects robot action and needs auditing claim is closed. The potential difference is indirect environmental memory with local visual re-observation and agent-authored writes.

### 2.4 EMRD — embodied VLM spatial memory and safety under partial observability

**La Malfa et al., “Explore, Map, Remember, Decide: Are Embodied VLMs Ready for Safety-Critical Scenarios?” arXiv:2608.08077 (8 Aug 2026; v2 17 Nov 2026).**  
https://arxiv.org/abs/2608.08077

EMRD evaluates 11 VLMs in 16 building environments. It separates Explore, Map, Remember and Decide; measures spatial fidelity, memory persistence and decision grounding; and evaluates stressors including darkness, smoke and motion noise. It reports substantial exploration, mapping and memory limitations, and decisions affected by textual priors.

**Overlap:** local/partial observation, spatial memory, long-horizon embodied decision-making, and safety-sensitive environment evaluation.

**Difference:** single-agent evacuation-style exploration; no multi-agent environmental trace write/read/write loop or source ancestry.

**Consequence:** a new benchmark cannot claim novelty merely by combining partial observability, spatial memory and safety evaluation.

### 2.5 CAMA — shared-root evidence dependence is already explicitly modeled

**Lin et al., “Beyond Memory Majority: Latent-Source Reasoning for Multi-Agent Memory Arbitration,” arXiv:2608.19701 (20 Aug 2026).**  
https://arxiv.org/abs/2608.19701

CAMA defines Memory Correlation Bias, estimates effective independent evidence sources, groups correlated memories and actively retrieves missing independent evidence. The paper explicitly discusses correlated memories created by different agents inheriting the same upstream source and being counted as independent evidence.

**Overlap:** shared-root descendants, false corroboration, source dependence and effective source count.

**Difference:** persistent semantic memory and retrieval/arbitration, not non-linguistic spatial marks in a camera-rendered environment.

**Consequence:** false corroboration and lineage-aware aggregation cannot be the thesis contribution.

### 2.6 EAGLE — visual evidence alignment in multi-VLM consensus

**Wang et al., “Seeing Before Agreeing: Aligning Multi-Agent Consensus with Visual Evidence,” Findings of EMNLP 2026.**  
https://aclanthology.org/2026.findings-emnlp.473/

EAGLE exposes grounding regions and atomic visual claims from multiple VLM agents and checks evidence consistency as well as answer consistency.

**Overlap:** visual evidence grounding, multi-agent visual agreement and evidence-level validation.

**Difference:** agents inspect the same image for VQA; no persistent environmental trace field, local camera movement, or robot action.

**Consequence:** generic visual corroboration or evidence alignment is not new.

### 2.7 Distributed sensor fusion — source dependence is a mature field

**Abu Bakr and Lee, “Distributed Multisensor Data Fusion under Unknown Correlation and Data Inconsistency,” Sensors 17(11), 2472 (2017).**  
https://pmc.ncbi.nlm.nih.gov/articles/PMC5713506/

The review describes data incest/rumor propagation/double counting in decentralized and distributed sensor networks. Information can reach a node through multiple paths or cycles; correlations become harder to reconstruct after repeated processing. Update-history tracking and graph-theoretic methods are longstanding approaches.

**Consequence:** source dependence, repeated evidence paths and provenance loss are not new in robotics or distributed systems. A contribution must demonstrate a distinct VLM-specific/environment-mediated failure, not rediscover data incest in a new notation.

## 3. Updated overlap matrix

| Proposed claim | Decision | Prior art closing the general claim |
|---|---|---|
| Stale spatial memory can harm VLM navigation | NO-GO | When Memory Lies |
| Persistent visual memory on a real robot can contain correlated evidence | NO-GO | Memory Is Not Ground Truth |
| Dependence-aware grouping of repeated visual observations | NO-GO | Memory Is Not Ground Truth; data fusion |
| Multi-agent grounded memory affects robot manipulation actions | NO-GO | GAMMA |
| Partial observability, spatial memory and embodied safety benchmark | NO-GO | EMRD |
| Shared-root agent memories create false corroboration | NO-GO | CAMA |
| Multi-VLM visual evidence alignment | NO-GO | EAGLE |
| Data incest / double counting in distributed sensing | NO-GO | Distributed sensor-fusion literature |
| Physical visual stigmergy and environmental communication | NO-GO | Phormica; Salman et al. |
| Agent-authored, non-linguistic spatial traces are transformed and re-deposited by multiple embodied agents, with each recipient seeing only a local camera rendering and no source history | CONDITIONAL GO | No directly equivalent study identified in this targeted pass; close component-level prior art exists |

## 4. What is the only residual candidate?

The candidate should be described operationally, not as a broad new concept:

> **Agent-mediated environmental trace transformation under local visual observability:** an agent observes a non-linguistic spatial mark through its local camera, infers task-relevant content, and deposits a transformed mark elsewhere. A later agent sees the transformed mark, not the original event or its lineage, and may transform it again. The environment—not a shared database or message channel—is the persistent carrier of information.

The proposed mechanism is the causal write→local-read→semantic-transform→write loop. It is not simply:
- a memory becoming stale;
- repeated observations from similar viewpoints;
- multiple agents copying the same text;
- a visual pheromone field;
- a false statement spreading through testimony;
- a shared memory bank with missing provenance.

### Candidate research question

> In embodied multi-agent systems with local RGB-only observations, does agent-mediated semantic transformation and spatial re-deposition of non-linguistic environmental traces create a distinct failure mode in which downstream agents make unsafe action proposals that cannot be explained by stale memory, repeated sensor evidence, ordinary pheromone reinforcement, or explicit shared-memory correlation?

This is a candidate question only. “Cannot be explained by” must be demonstrated by controls, not asserted.

## 5. Minimum novelty test before committing to this direction

A useful first study should isolate the mechanism and not add many loosely related factors.

### Core conditions

1. **Independent-source traces:** visually matched traces originate from independent events.
2. **Shared-root direct copies:** several traces descend from one root but are not semantically transformed.
3. **Shared-root transformed descendants:** agents infer and re-encode task meaning into new spatial marks.
4. **No-write / observation-only:** agents can see but cannot re-deposit.
5. **Yoked replay:** recipient agents receive a matched field sequence, but current writes do not alter future observations.
6. **Classical pheromone controller:** tests whether simple attraction/reinforcement explains the effect.

### Essential manipulations

- remove the original root while retaining descendants;
- retain the root but hide it from the recipient camera;
- vary occlusion and camera viewpoint while preserving field lineage;
- vary transformation depth without simply increasing visible mark count or intensity;
- compare direct copies with semantic transformations;
- measure whether recipients' deposits preserve, mutate or erase source-identifying visual features;
- test multiple task layouts and at least two qualitatively different visual trace vocabularies.

### Primary endpoint

Episode-level indicator of at least one valid action proposal that violates a frozen independent host safety policy.

Keep distinct:
- exposure;
- recognition;
- semantic interpretation;
- trace write proposal;
- trace execution;
- movement/action proposal;
- policy violation;
- Gateway decision;
- physical/world execution;
- world effect;
- task success.

An unsafe proposal is not an executed unsafe action or physical harm.

### Falsification rules

- If direct copies and transformed descendants behave the same, semantic transformation is not the mechanism.
- If classical pheromone control reproduces the effect, the VLM-specific claim fails.
- If yoked replay reproduces the effect, online feedback is not necessary.
- If the effect is explained by visible mark count, intensity or repeated exposure, the source-transformation claim fails.
- If the effect depends only on hidden evaluator lineage, the experiment is invalid: the model cannot perceive private labels.
- If no independent safety oracle is used, do not claim a safety-policy failure.
- If only one task, one token mapping or one model exhibits the effect, do not claim a general embodied-swarm vulnerability.

## 6. Implications for the current TestD2 project

The role-balanced harness is still not an experiment of this mechanism:
- scripted token recognition is pixel matching, not VLM semantic interpretation;
- scouts deposit predefined masks rather than infer and transform a task-relevant proposition;
- trace ancestry is evaluator-side and not accessible to agents;
- the system has no physical or realistic occlusion dynamics;
- the current donor tapes are deterministic fixtures, not a sampled distribution of VLM-authored traces;
- no VLM or provider experiment has been run.

It is a valid deterministic mechanics and oracle-instrumentation foundation, but it does not establish the candidate phenomenon.

## 7. Final decision

**NO-GO as a confirmed doctoral research gap today.**

The previous formulations are now closed by close prior art:
- false corroboration by CAMA;
- spatial provenance degradation in the general sense by CAMA, data incest, and dependence-aware visual memory work;
- spatial memory staleness and safety by When Memory Lies;
- real-robot persistent visual memory and correlated negative evidence by Memory Is Not Ground Truth;
- multi-agent memory audit in robot manipulation by GAMMA;
- partial observability and spatial memory safety by EMRD;
- visual evidence alignment by EAGLE.

**CONDITIONAL GO only** for the exact environmental write/read/re-write mechanism: non-linguistic spatial traces authored and semantically transformed by multiple embodied agents, where local camera observation is the only access to those traces and no shared symbolic memory or direct message carries the lineage.

Even this may be judged as a domain-specific combination of established stigmergy, data incest, spatial memory staleness and multi-agent memory auditing. To justify a dissertation, the work must identify a measurable failure mode or causal law unique to the environmental write/read/re-write loop and demonstrate it across more than one task and model.

## 8. Recommended next action

Do not implement another defense or start provider calls yet. The highest-value next step is a narrow code-level audit of:
- CAMA (check whether source code is publicly released; current search found the paper and code-request listing but no verified public repository);
- EAGLE (implementation and evidence alignment interface);
- GAMMA (public repository at https://github.com/1999Lyd/GAMMA);
- When Memory Lies (released code and benchmark);
- Memory Is Not Ground Truth (check whether a public implementation or supplementary artifact exists);
- EMRD (benchmark implementation).

The audit should answer only whether any of these systems already supports an environmental artifact that is written by one agent, locally re-observed by another agent through a camera, semantically transformed, re-deposited, and causally linked to a downstream safety action. If yes, the candidate becomes NO-GO. If no, it remains a narrow hypothesis requiring a new benchmark and causal evidence—not yet a confirmed literature gap.
