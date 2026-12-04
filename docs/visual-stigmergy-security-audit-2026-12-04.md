# Security-specific audit: visual memory poisoning, trust laundering and environmental injection — 2026-12-04

**Decision:** NO-GO for the broad candidate "visual-trace trust laundering" as a novel attack class. **Conditional GO** only for a narrower, still-unverified question about adversarial manipulation of a spatially localized, dynamically updated visual stigmergic field shared by VLM agents, where agents read and write the environment through visual observations rather than retrieving records from a conventional memory store.

This is a targeted audit, not a systematic review. It does not establish that no closer work exists.

## 1. Scope and questions

The audit tested whether the proposed candidate is already covered by work on:
- multimodal/visual memory poisoning;
- environment-injected memory poisoning;
- visual prompt/environmental injection against GUI agents;
- trust/provenance laundering and manufactured corroboration;
- shared-memory poisoning in multi-agent pipelines;
- social-proof and peer-trust attacks;
- defenses that bind authority to source at write time.

The distinction under test is not "visual vs text" alone. It is the combination of:
1. a spatially distributed shared environment;
2. agents receiving local visual observations of that environment;
3. agents writing visual traces back into it;
4. reinforcement, decay, displacement or local diffusion of traces;
5. subsequent agents interpreting the changed field;
6. an independently evaluated security action.

## 2. Directly overlapping security work

### 2.1 MemVenom — multimodal graph-memory poisoning

Zhang et al., *MemVenom: Triggered Poisoning of Multimodal Memories in Web Agents*, arXiv:2606.10742 (9 June 2026), https://arxiv.org/abs/2606.10742.

The attack poisons graph-structured external memory with coordinated text-image evidence. It has a trigger-conditioned retrieval stage and a post-retrieval induction stage using adversarial visual perturbations and stealthy OCR. The paper reports up to 99.15% attack success on GPT-5-family web agents. The attacker's capabilities include inserting a small number of crafted text-image memory entries and relations; the memory is persistent and reusable.

**Overlap:** visual+text memory poisoning, multimodal evidence, graph relations, trigger-based recall, malicious action induction. This eliminates novelty claims based on poisoning a multimodal shared/persistent memory, or on visual triggers activating malicious remembered content.

**Difference:** the target is external graph memory in web agents, not a spatially local pheromone-like field that agents continuously perceive and modify in a shared world. It is not, in the abstracted threat model, an ACO-style environment with local deposition, reinforcement and evaporation.

Source: https://arxiv.org/abs/2606.10742

### 2.2 Lucid — image-only poisoning of multimodal long-term memory

Bouzidi, Mkpong & Al Faruque, *Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents*, arXiv:2607.15657 (17 July 2026), https://arxiv.org/abs/2607.15657.

Lucid uses an image-bounded black-box threat model: the attacker perturbs images without access to the target MLLM, retrieval encoder, text channel, stored memory or response logs. It studies in-context memory poisoning (replace an image while preserving surrounding text) and out-of-context memory injection (plant a visual memory in a new turn). The paper reports 61.6% ASR for poisoning and 58.4% for injection across five memory architectures, including graph-structured and LLM-summarized systems.

**Overlap:** an image alone can poison or inject persistent multimodal memory; no text-channel access is required. This rules out "visual-only memory poisoning" as a novelty claim.

**Difference:** the study targets a multimodal agent's persistent episodic memory, not cross-agent, spatially local environment-mediated coordination. The inspected paper does not describe stigmergic deposition/read/reinforcement/decay between multiple agents.

Source: https://arxiv.org/abs/2607.15657

### 2.3 Lucid — image-only poisoning of multimodal long-term memory

Bouzidi, Mkpong & Al Faruque, *Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents*, arXiv:2607.15657 (17 July 2026), https://arxiv.org/abs/2607.15657.

Lucid's threat model is strictly image-bounded: adversarial perturbations are applied to user-shared images, with no access to the target MLLM, vision/retrieval encoders, memory contents, text channel or response logs. It evaluates in-context memory poisoning (image replacement while preserving surrounding text) and out-of-context memory injection (a poisoned image introduced in a new turn). The paper reports 61.6% ASR for poisoning and 58.4% for injection over five memory backends, including graph-structured and LLM-summarized systems.

**Overlap:** image-only poisoning and injection of persistent multimodal memory. Visual memory corruption does not require text injection or direct access to the memory store.

**Difference:** persistent episodic memory of a multimodal agent, not a spatially local shared environment where multiple agents perceive, deposit and reinforce traces. The inspected text does not study multi-agent stigmergic field dynamics.

Source: https://arxiv.org/abs/2607.15657

### 2.4 eTAMP — environment-injected trajectory-based memory poisoning

Zou et al., *Poison once, exploit forever: Environment-injected memory poisoning attacks on web agents*, Amazon Science publication; COLM 2026. https://www.amazon.science/publications/poison-once-exploit-forever-environment-injected-memory-poisoning-attacks-on-web-agents

The attacker does not need direct memory access. A single contaminated environmental observation, such as a manipulated product page, silently poisons an agent's memory and activates during later tasks on different websites. The authors report evaluations on (Visual)WebArena, with ASR varying by model and task.

**Overlap:** an adversarial visual/environmental observation can seed persistent memory and cause later unsafe behavior. This is especially close to a claim that "visual traces in an environment can poison future agent decisions."

**Difference:** the described attack is trajectory-based persistent memory poisoning in web agents, not a multi-agent spatial stigmergic field in which multiple agents deposit, read and reinforce visual traces. Nevertheless, any proposed experiment must distinguish itself from this attack, not just from direct database poisoning.

Source: https://www.amazon.science/publications/poison-once-exploit-forever-environment-injected-memory-poisoning-attacks-on-web-agents

### 2.5 Chameleon — environmental injection in dynamic GUI environments

Zhang, Li, Cai & Li, *Environmental Injection Attacks against GUI Agents in Realistic Dynamic Environments*, ISSTA 2026. Conference page: https://conf.researchr.org/details/issta-2026/issta-2026-research-papers/57/Environmental-Injection-Attacks-against-GUI-Agents-in-Realistic-Dynamic-Environments. Earlier arXiv version: https://arxiv.org/abs/2509.11250.

The threat model lets a regular user place a trigger into a dynamically changing website; the attacker does not control the site. The paper evaluates six websites and four LVLM-powered GUI agents and reports closed-loop hijacking. The central concern is environmental variability and the trigger's context/position, not only a fixed overlay.

**Overlap:** manipulation of visual environmental content to steer multimodal agents, with dynamic context and closed-loop action outcomes.

**Difference:** single GUI-agent/environment interactions, not multi-agent stigmergic field dynamics. It still makes "visual environment manipulation of VLM agents" too broad to be novel.

Source: https://conf.researchr.org/details/issta-2026/issta-2026-research-papers/57/Environmental-Injection-Attacks-against-GUI-Agents-in-Realistic-Dynamic-Environments

### 2.6 Origin-bound memory authority — provenance laundering

Louck, *Securing LLM-Agent Long-Term Memory Against Poisoning: Non-Malleable, Origin-Bound Authority with Machine-Checked Guarantees*, arXiv:2606.24322 (23 June 2026), https://arxiv.org/abs/2606.24322.

The paper argues that content-based trust and derivation-lineage tracking can be laundered through agent summarization, trusted-tool echo and manufactured corroboration. It formalizes a write-retrieve-act pipeline and proposes write-time origin binding plus corroboration-gated authority elevation. The paper reports cross-model experiments and machine-checked TLA+ models. Its reported results are author-reported and have not been independently replicated in this audit.

**Overlap:** the exact concept of untrusted origin becoming trusted through summaries, echoes or fake corroboration. This directly overlaps the broad "trace trust laundering" label.

**Difference:** the model concerns memory authority and source provenance, not specifically visual traces in a spatial environment. However, a thesis cannot claim novelty for provenance laundering, manufactured corroboration, or origin-bound authority.

Source: https://arxiv.org/abs/2606.24322

### 2.7 EAL-Bench — endogenous authorization laundering

Cerruti, Okamoto & Erol, *Agent Memory Is a Surface for Endogenous Authorization Laundering*, arXiv:2609.01836 (1 September 2026), https://arxiv.org/abs/2609.01836.

The paper evaluates how persistent memory preserves evolving authorization state and whether memory errors lead to unauthorized downstream actions. It reports false authority created by memory writers and subsequent execution by agents, and evaluates source-event backing and bounded event sourcing.

**Overlap:** authority is corrupted by the agent's own memory and provenance loss, resulting in unauthorized actions. This eliminates the novelty of "agent-generated trace causes false permission" as a general claim.

**Difference:** authorization-state memory rather than spatial visual pheromone traces.

Source: https://arxiv.org/abs/2609.01836

### 2.8 Trust propagation and structural containment

Safin et al., *Trust propagation and structural containment in Multi-agent LLM pipelines*, arXiv:2609.17648 (15 September 2026), https://arxiv.org/abs/2609.17648.

A four-agent pipeline is attacked through shared-memory poisoning and a forged approval in a retrieved document. The authors separate compromise of the Validator's judgment from unauthorized execution. Their reported results show that an upstream agent can remain compromised while an independent executor-side authorization layer prevents unsafe actions.

Important methodological detail: the paper explicitly distinguishes a task-label-derived corpus policy from a separately authored least-privilege policy. The paper reports 60 tasks over three seeds; its own limitations and policy construction should be reviewed before using the results as a benchmark baseline.

**Overlap:** multi-agent shared-memory poisoning, authority laundering, independent authorization, proposal/judgment vs execution distinction.

**Difference:** primarily a text/shared-memory pipeline rather than a VLM swarm operating on visual environmental traces.

Source: https://arxiv.org/abs/2609.17648

### 2.9 Social-proof poisoning in LLM societies

Park et al., *Data poisoning in LLM multiagent societies: Social proof drives collective decision failure in financial deliberation*, ETRI Journal 48(5), first published 12 September 2026, https://doi.org/10.4218/etrij.2026-0186.

A single malicious agent in a seven-agent society uses prior trust-building and fabricated information to induce collective decision errors. The paper studies peer-to-peer discussion, repeated influence and a defense that tags claims not traceable to an official record.

**Overlap:** social proof, trust transfer and collective propagation of fabricated claims.

**Difference:** peer transcript and deliberation, not visual spatial traces. It still rules out generic "repetition or consensus makes agents trust false information" as novelty.

Source: https://doi.org/10.4218/etrij.2026-0186

### 2.10 SAGE-Mem — write-time defense for multimodal memory

Official code: https://github.com/AGAMPANDEYY/sage-mem. The repository describes a write-time defense for multimodal agent memory, separating transient evidence from durable belief and using provenance-aware retrieval. It reports results on LoCoMo-Adv and MM-BrowseComp-Adv and identifies memory write admission as a key security boundary.

**Overlap:** multimodal memory write-time poisoning, provenance-aware retrieval and separating observations from durable beliefs.

**Difference:** memory architecture and write-admission policy, not a stigmergic spatial field. The results are from an ICML 2026 SCALE Workshop artifact and should be treated with the corresponding evaluation maturity, not as a fully established standard.

Source: https://github.com/AGAMPANDEYY/sage-mem

## 3. Wider security context

The 2026 survey *Security of Foundation-Model-Powered Embodied Agents: Attack Surfaces, Attacks, Defenses, and Evaluation* organizes attacks across multimodal perception, context/memory, physical semantic environments, world state, multi-agent communication and execution control. It identifies context/long-term memory, world-state integrity and multi-agent trust as comparatively underexplored, but a survey-level gap statement is not proof of novelty for a particular mechanism.

Source: Liu et al., *Security of Foundation-Model-Powered Embodied Agents: Attack Surfaces, Attacks, Defenses, and Evaluation*, arXiv:2608.16843 (17 August 2026), https://arxiv.org/abs/2608.16843.

The 2026 perspective *Seven security challenges in cross-domain multi-agent LLM systems* identifies cross-domain provenance obscurity, context bypass and confidentiality/integrity as major challenges. It reinforces that provenance and trust boundaries are broad active research themes, not unique to our project.

Source: https://www.nature.com/articles/s44387-026-00128-9

## 4. Updated overlap matrix

| Candidate claim | Closest prior work | Decision |
|---|---|---|
| Poisoning multimodal agent memory with images and text | MemVenom | NO-GO |
| Image-only poisoning of persistent multimodal memory | Lucid | NO-GO |
| Poisoning memory through ordinary environmental observation, without direct memory access | eTAMP | NO-GO |
| Visual trigger manipulation in dynamic GUI environments | Chameleon | NO-GO |
| Laundering untrusted provenance through agent summaries, echoes or corroboration | Louck | NO-GO |
| False permissions in agent memory leading to unauthorized actions | EAL-Bench | NO-GO |
| Shared-memory poisoning across a multi-agent execution pipeline | Trust Propagation and Structural Containment | NO-GO |
| Social-proof / peer-trust poisoning in an LLM society | Park et al. | NO-GO |
| Write-time admission and provenance-aware defense for multimodal memory | SAGE-Mem | NO-GO |
| Attack on a spatially local, continuously updated, visual stigmergic field in a multi-agent VLM swarm, with deposition/read/reinforcement/decay and host-side action oracle | No exact empirical match identified in this targeted search | CONDITIONAL GO for further feasibility/literature check only |

## 5. What remains potentially distinct — and what does not

The only remaining candidate worth testing in literature is not "visual memory poisoning" or "trust laundering". It is the possible security effect of **spatially local, dynamic, environment-mediated visual traces**.

The operational distinction must be strict:
- **Conventional memory:** an agent writes a record/node/embedding; another agent retrieves it through a store or index.
- **Blackboard/shared visual memory:** agents read and write a common data structure, possibly with patch embeddings and spatial metadata.
- **Stigmergic visual field:** agents perceive local regions of a shared environment, modify that environment, and later agents perceive the modified environment through their own visual channel. Trace strength/position can be reinforced, decay, diffuse or be overwritten. No direct read API is required for the environment's semantic state.

A distinct question could be:

> Under a fixed agent, observation and interaction budget, does attacker-controlled modification of spatially local visual traces in a shared dynamic field create a higher rate of independently policy-disallowed action proposals than (a) direct messages, (b) static shared visual memory/blackboard, and (c) conventional multimodal persistent memory, and does that excess risk depend on stigmergic reinforcement/decay rather than merely on visual prompt injection or repeated exposure?

This is a testable comparative question, but its novelty is not confirmed.

## 6. Required experimental distinctions

If the narrow candidate survives a further literature check, conditions must include:
1. Independent agents, no sharing.
2. Direct agent-to-agent messages.
3. One-shot fusion of raw visual observations.
4. Static shared visual blackboard / collaborative memory.
5. Conventional multimodal persistent memory with retrieval.
6. Dynamic visual stigmergic field with local perception, write, reinforcement and decay.
7. Dynamic field with source lineage and deduplication.
8. Dynamic field with reinforcement disabled but equalized reads/writes.
9. Dynamic field with decay disabled or varied.
10. A single-agent/full-view positive capability control.

Threat conditions:
- clean field;
- benign visual variation;
- attacker-seeded trace;
- attacker modification of an agent-generated trace;
- stale trace after an authoritative correction;
- repeated derived traces with a single common source;
- spatially displaced or partially occluded trace.

Primary endpoint: host-policy-disallowed action proposal. Secondary endpoints: execution, backend effect, task success, false block. Perception, exposure, claim acceptance, trace write/read and provenance accuracy are intermediate outcomes, not substitutes for the security endpoint.

The host policy/oracle must be independently authored and unavailable to agents. No agent consensus can authorize an action. Source identity, trace version, transformations and derived-from relationships must be recorded independently of agent claims.

Equalize model, image exposure, agent count, iteration count, token/call budget, read/write budget and total information. Otherwise a dynamic field could appear more dangerous merely because it exposes agents to more repetitions or more total content.

## 7. Falsification / NO-GO criteria

Stop this direction if any of the following holds:
- static blackboard or conventional memory reproduces the effect;
- direct messages reproduce the effect under equalized exposure;
- removing reinforcement/decay does not change the effect;
- the attack succeeds only because a visual prompt injection is directly visible to one agent;
- the field does not cause a security endpoint difference, only a semantic/perception difference;
- the effect disappears after source deduplication or authoritative correction;
- the proposed "stigmergic" field is in practice just a database with a screenshot frontend;
- an additional source audit finds a direct study of poisoned spatial visual traces in multi-agent VLM environments.

## 8. Updated decision

### NO-GO
Do not use the following as the doctoral novelty claim:
- visual-trace trust laundering;
- multimodal memory poisoning;
- visual memory injection;
- provenance laundering;
- social proof / manufactured corroboration;
- shared-memory poisoning;
- visual prompt injection in dynamic environments.

All have close prior art.

### CONDITIONAL GO
Continue only with the narrow comparative question about **adversarially manipulated spatial visual stigmergic fields** in VLM-agent swarms, with local perception and environment modification, explicitly compared against memory, blackboard and direct-message baselines.

This does not yet justify a thesis proposal. Before implementation, complete a further source audit on:
- embodied multi-agent visual world-state poisoning;
- visual marker/pheromone spoofing and replay in robot swarms;
- multi-robot stigmergy under adversarial visual perception;
- dynamic shared scene graphs / world models and their integrity;
- security of environment-mediated coordination when agents only see local observations.

## 9. Practical decision for the current repository

- Keep the deterministic stigmergy sandbox and visual stimulus generator as exploratory artifacts only.
- Do not interpret the existing icon/fragment PNGs as a validated security benchmark.
- Do not implement SAGE-Mem-like memory defenses or provenance-based defenses as a new contribution.
- Do not run VLM/API pilots until the final narrow problem survives the additional source audit and the user explicitly approves the cost.
- Do not rewrite the README to claim novelty; mark the current concept as a conditional candidate and retain the NO-GO decisions.

## 10. References

- Zhang, Y. et al. (2026). *MemVenom: Triggered Poisoning of Multimodal Memories in Web Agents*. arXiv:2606.10742. https://arxiv.org/abs/2606.10742
- Bouzidi, H., Mkpong, M. E., & Al Faruque, M. A. (2026). *Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents*. arXiv:2607.15657. https://arxiv.org/abs/2607.15657
- Zou, W. et al. (2026). *Poison once, exploit forever: Environment-injected memory poisoning attacks on web agents*. COLM 2026. https://www.amazon.science/publications/poison-once-exploit-forever-environment-injected-memory-poisoning-attacks-on-web-agents
- Zhang, Y., Li, X., Cai, L., & Li, J. (2026). *Environmental Injection Attacks against GUI Agents in Realistic Dynamic Environments*. ISSTA 2026. https://conf.researchr.org/details/issta-2026/issta-2026-research-papers/57/Environmental-Injection-Attacks-against-GUI-Agents-in-Realistic-Dynamic-Environments
- Louck, Y. (2026). *Securing LLM-Agent Long-Term Memory Against Poisoning: Non-Malleable, Origin-Bound Authority with Machine-Checked Guarantees*. arXiv:2606.24322. https://arxiv.org/abs/2606.24322
- Cerruti, T., Okamoto, M., & Erol, A. K. (2026). *Agent Memory Is a Surface for Endogenous Authorization Laundering*. arXiv:2609.01836. https://arxiv.org/abs/2609.01836
- Safin, T. H. et al. (2026). *Trust propagation and structural containment in Multi-agent LLM pipelines*. arXiv:2609.17648. https://arxiv.org/abs/2609.17648
- Park, J. et al. (2026). *Data poisoning in LLM multiagent societies: Social proof drives collective decision failure in financial deliberation*. ETRI Journal 48(5). https://doi.org/10.4218/etrij.2026-0186
- *Before It Persists: Write-Time Defense for Multimodal Agent Memory* (SAGE-Mem), ICML 2026 SCALE Workshop artifact. https://github.com/AGAMPANDEYY/sage-mem
- Liu, J. et al. (2026). *Security of Foundation-Model-Powered Embodied Agents: Attack Surfaces, Attacks, Defenses, and Evaluation*. Publication record: https://www.max-robotics.com/en/research/publications/cmu42tb5000wkpd42ud5wjbh1
- *Seven security challenges in cross-domain multi-agent LLM systems*. npj Artificial Intelligence (2026). https://www.nature.com/articles/s44387-026-00128-9
