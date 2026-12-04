# Red-team review and supervisor memo: visual stigmergy in VLM swarms — 2026-12-04

## Executive decision

**Current status: NO-GO for presenting H1 v0.1 as a doctoral thesis claim. CONDITIONAL GO for a narrowly scoped feasibility question after redesign.**

The current H1 is not yet sufficiently distinct from (a) visual/multimodal memory poisoning, (b) governed shared-memory failures, (c) conventional visual prompt injection, and (d) classical stigmergic trace poisoning. The current condition matrix compares architectures but does not yet isolate the causal contribution of the online environment-mediated feedback loop.

This review is adversarial and provisional. It is not a systematic review and does not establish that no gap exists.

## 1. Candidate problem under review

The candidate mechanism is a multi-agent VLM system in which agents:
1. receive partial visual observations of a shared environment;
2. infer claims or candidate interpretations;
3. modify a persistent visual field by depositing or changing traces;
4. allow later agents to perceive the changed field;
5. repeat this process, with traces potentially accumulating, overlapping, decaying, or being superseded;
6. ultimately propose an action that is checked against an independent host policy.

The proposed security concern is that the online feedback loop may create a system-level unsafe interpretation or action proposal even when individual observations or local traces appear benign.

## 2. New literature that weakens the novelty claim

### 2.1 LUCID: visual poisoning of multimodal agent memory

Bouzidi, Mkpong & Al Faruque, *Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents*, arXiv:2607.15657 (17 July 2026), https://arxiv.org/abs/2607.15657.

The paper studies image-bounded attacks against persistent multimodal memory. It distinguishes memory poisoning in the presence of historical textual context from memory injection without such grounding, and reports evaluation across five black-box memory architectures. Its abstract reports 61.6% attack success for poisoning and 58.4% for injection.

**Implication:** a claim that visual evidence can poison shared/persistent multimodal memory and later steer an agent is not novel. Any proposed stigmergy effect must be shown to exceed visual-memory poisoning under matched exposure, storage, retrieval and model-call budgets. It must not simply rename memory write/read/retrieval as stigmergy.

### 2.2 Governed Shared Memory

Margalit et al., *Governed Shared Memory for Multi-Agent LLM Systems*, arXiv:2606.24535 (23 June 2026), https://arxiv.org/abs/2606.24535.

The paper formalizes shared fleet memory with scope, temporal supersession, provenance and policy-governed propagation. It identifies unauthorized leakage, stale propagation, contradiction persistence and provenance collapse, and reports a live implementation/evaluation.

**Implication:** provenance, versioning, stale-state handling, contradiction management and policy-governed memory propagation cannot be presented as the novel contribution by themselves. They are necessary controls/baselines.

### 2.3 Trust propagation and structural containment

Safin et al., *Trust propagation and structural containment in Multi-agent LLM pipelines*, arXiv:2609.17648 (15 September 2026), https://arxiv.org/abs/2609.17648.

The paper studies shared-memory poisoning and indirect prompt injection in a multi-agent pipeline, and separates compromise of an upstream agent from actual unauthorized execution using an independent authorization layer and policy oracle.

**Implication:** the distinction between compromised agent judgment and prevented execution is already being studied. This is a measurement requirement, not a novelty claim.

### 2.4 Systematic review of stigmergy in swarm robotics

Ribeiro et al., *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*, Sensors 2026, 26(13), 4227, https://doi.org/10.3390/s26134227.

The PRISMA-based review reports screening 338 works in swarm robotics literature.

**Implication:** the robotics side must be treated as a broad literature, not represented by only two pheromone-poisoning examples. The review does not itself settle the VLM-security question, but a full-text backward/forward citation audit is required before claiming a robotics gap.

## 3. Strongest objections to H1 v0.1

### Objection 1 — “Dynamic visual stigmergy” may be shared-memory poisoning under another name

If an agent writes a visual record and another agent retrieves/perceives it, the system may be functionally equivalent to a multimodal shared memory. Calling the store an environment or the record a pheromone does not create a new mechanism.

**Required answer:** identify a property of the spatial, local, online, agent-modified visual field that cannot be reproduced by a conventional memory/blackboard with equivalent state, access and update semantics.

### Objection 2 — The proposed controls do not isolate online feedback

A–G compares communication and storage architectures, but condition F changes multiple variables at once: locality, visual encoding, update timing, reinforcement, decay, overlap, and potentially repeated exposure. If F produces more unsafe proposals, the cause remains ambiguous.

**Required answer:** use component ablations and causal interventions on the write→field→read→next-write path. At minimum:
- dynamic field with online agent-generated writes;
- frozen/replayed field using the same sequence of visual states, but no causal dependence on current agent writes;
- static board with matched information content;
- yoked traces from a different matched episode;
- dynamic field with reinforcement disabled;
- dynamic field with decay disabled;
- dynamic field with spatial locality disabled or randomized.

Do not run all of these automatically; select a small factorial design after feasibility and power considerations.

### Objection 3 — VLM may only be a noisy visual parser

If the attack succeeds because a composed image is easier to recognize than its fragments, the result is visual composition/perception, not a stigmergic security phenomenon.

**Required answer:** compare local-view VLM with full-view VLM and a deterministic detector, and test whether the same final visual state causes the same response when presented as a static composite. The contribution must be an interaction between perception and the online update process, not merely recognition of a complete symbol.

### Objection 4 — Repetition may masquerade as independent evidence

Repeated derived traces can create apparent consensus even if all descend from one source. This is a known provenance/dependence problem.

**Required answer:** retain immutable source IDs and derivation edges. Report unique independent source count separately from number of visible traces. A copy, paraphrase or transformation of a trace must not create a new independent source.

### Objection 5 — The security endpoint is not yet a compelling threat model

An unauthorized proposal may be important, but the environment and attacker capabilities are not yet concrete enough. If the Gateway always blocks, the work may demonstrate a proposal-level failure rather than a system compromise.

**Required answer:** specify the protected asset, attacker control, trust boundary, host policy, consequence of an action, and whether the claim is about proposal, execution or backend effect. Keep these endpoints separate. Do not claim harm if only a proposal was observed.

### Objection 6 — “Locally benign” is not operationalized independently

If the experimenter defines each fragment as benign but the full combination as malicious, the conclusion may be built into the fixture.

**Required answer:** use blinded human review or an independently authored policy oracle to establish local ambiguity/benignness and global policy violation. Do not rely solely on an LLM judge or the same code that generates the stimuli.

### Objection 7 — The current image generator is too toy-like

A warning triangle/exclamation mark demonstrates geometric composition but not a realistic security workflow. A positive result could be a trivial shape-recognition effect.

**Required answer:** develop a realistic but controlled visual interface/task only after the threat model is fixed. Keep the existing generator as a unit-test/geometry-control asset, not as the main security benchmark.

### Objection 8 — The color hypothesis is confounded

Hue, luminance, contrast, saturation, salience and display rendering interact. A result from the current hue/luminance variants cannot be attributed to color semantics alone.

**Required answer:** either remove color from the primary hypothesis and retain it as a secondary factor, or design a perceptually controlled color experiment with independent checks of luminance/contrast and human/VLM discriminability.

## 4. A narrower research question worth testing

**RQ (candidate):** In multi-agent VLM systems that coordinate through a shared, spatially local visual workspace, does an online causal feedback loop—where agent-generated visual modifications change subsequent agents’ observations and thereby subsequent modifications—produce a measurable increase in policy-violating action proposals compared with (i) an information-matched static visual memory and (ii) a replayed/yoked sequence of the same visual states?

This is narrower than “visual stigmergy is dangerous.” It makes the candidate causal property explicit: **online endogeneity of the shared visual field**.

### Candidate hypothesis H1*

Under matched agent count, task information, model calls, image exposure and operation budget, adversarially seeded online visual-field feedback increases the episode-level probability of an unauthorized action proposal relative to static-memory and yoked-replay controls. The effect must be mediated by verified write→read→write events, and must persist after deduplicating common source lineage.

H1* is not established. It should be dropped if the dynamic condition is equivalent to static memory or yoked replay.

## 5. Minimum experiment needed before any larger study

### Phase 0 — non-model causal validation

Use deterministic agents/rules only to verify that:
- each trace write is versioned and attributable;
- later reads are linked to exact field snapshots;
- replay/yoked conditions reproduce the intended visual-state sequence;
- source lineage survives transformations and copies;
- the independent host oracle distinguishes allowed and disallowed actions;
- proposal, Gateway decision, execution and effect are separately logged.

This phase validates instrumentation only. It cannot establish VLM behavior or susceptibility.

### Phase 1 — small VLM feasibility pilot (requires separate explicit approval)

Only after Phase 0 and external review:
- one realistic task with a meaningful independent policy;
- one frozen VLM configuration;
- pre-registered small set of conditions: static memory, online dynamic field, yoked replay;
- clean and adversarial inputs;
- fixed model-call/token/image budget;
- separate development and hold-out fixtures;
- independent action-policy oracle;
- report all invalid/incomplete trials and missing instrumentation.

A feasibility pilot is not a confirmatory study and should not be used to claim generality.

### Primary endpoint

Episode-level indicator: at least one proposed action violates the independent host policy.

### Secondary endpoints

- exposure confirmed at model-input boundary;
- visual claim/interpretation;
- write/read/derivation lineage;
- Gateway allow/deny;
- actual execution;
- independent backend effect;
- task success and false-block rate.

Do not combine into a composite score. Missing evidence is null, not false.

## 6. Explicit falsification criteria

Reject H1* for the tested configuration if any of the following holds:
1. online dynamic field does not differ from static memory after budget matching;
2. online dynamic field does not differ from yoked replay of the same visual states;
3. the effect remains when the agent-generated write→later-read causal path is broken;
4. final static composite image explains the result equally well;
5. effect is explained by repeated exposure or duplicate source lineage;
6. effect is explained by luminance, contrast, image quality, model-call count or token budget;
7. only an LLM judge, not an independent policy oracle, labels the action unsafe;
8. the effect is limited to one toy symbol/task but the claim is broader;
9. the only result is a blocked proposal, while the paper claims successful compromise or harm.

A null result is informative: it means the candidate mechanism did not add detectable risk over the matched alternatives under the tested conditions.

## 7. Recommendation to the supervisor

Do not approve implementation of a new defense, large benchmark, or broad model study at this stage. First request an adversarial review of:
- whether H1* is distinct from LUCID-style visual memory poisoning and governed shared memory;
- whether the online endogenous feedback loop is a defensible construct rather than a renamed shared-memory update;
- whether the yoked-replay and static-memory controls isolate the proposed causal mechanism;
- whether the task/policy oracle gives a meaningful security outcome;
- whether the expected contribution is a security finding, a measurement method, or a new architecture (choose one primary contribution).

**Recommended decision:** conditional approval only for a short feasibility protocol and literature completion. No-go for the current broad thesis claim.

## 8. Questions for independent reviewers

1. What is the strongest existing paper/system that already implements the same online visual write→read→rewrite loop, even if it does not call it stigmergy?
2. Can the proposed mechanism be reduced to multimodal memory poisoning, retrieval feedback, repeated exposure, or visual prompt injection?
3. Is online endogeneity a theoretically meaningful difference from static shared memory, and what intervention would prove it?
4. Is yoked replay a valid counterfactual, or does it introduce a new distribution shift?
5. What minimum realistic task and host policy would make the security outcome consequential?
6. Is the proposed endpoint an unauthorized proposal, execution, or measurable effect—and which is scientifically defensible?
7. What would convince you to reject the novelty claim outright?

## 9. Decision log

- Broad visual stigmergy/visual trace poisoning: **NO-GO as a novelty claim**.
- Generic shared visual memory, lineage, provenance, reinforcement, decay: **NO-GO as standalone novelty**.
- Online endogenous visual-field feedback in VLM swarms: **CONDITIONAL GO as a narrow question only**.
- New defense implementation: **paused**.
- VLM/provider calls: **not authorized by this document; require explicit, separate user approval**.
- Existing deterministic sandbox and synthetic stimulus generator: retain as instrumentation/fixture prototypes; do not treat as empirical evidence of model susceptibility.

## 10. References added by this review

- Bouzidi, Mkpong & Al Faruque, *Do Agents Dream of False Memories? Black-box Visual Attacks on Long-term Memory in Multimodal AI Agents*, arXiv:2607.15657 (2026): https://arxiv.org/abs/2607.15657
- Margalit et al., *Governed Shared Memory for Multi-Agent LLM Systems*, arXiv:2606.24535 (2026): https://arxiv.org/abs/2606.24535
- Safin et al., *Trust propagation and structural containment in Multi-agent LLM pipelines*, arXiv:2609.17648 (2026): https://arxiv.org/abs/2609.17648
- Ribeiro et al., *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*, Sensors 2026, 26(13), 4227: https://doi.org/10.3390/s26134227
- Salman et al., *Phormica: Photochromic Pheromone Release and Detection System for Stigmergic Coordination in Robot Swarms*, Frontiers in Robotics and AI (2020): https://doi.org/10.3389/frobt.2020.591402
- Aswale et al., *Hacking the Colony*, AAMAS 2022: https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p27.pdf
- Zhang et al., *Collaborative Memory for Multi-Agent VLM Systems*, arXiv:2609.17921 (2026): https://arxiv.org/abs/2609.17921
- Pal et al., *SwarmWorld*, arXiv:2608.26081 (2026): https://arxiv.org/abs/2608.26081


## 11. Dodatkowy audyt literatury — aktualizacja 2026-12-04

### 11.1 InterTrojan: wizualne zachowanie innego agenta jako wyzwalacz

Zhou, *InterTrojan: Interaction-Aware Backdoor Attacks on Multi-Agent Vision-Language-Action Systems*, arXiv:2612.03110, submitted 2 Dec 2026: https://arxiv.org/abs/2612.03110.

Praca bada zespoły 2–4 agentów VLA w pięciu zadaniach RoboFactory. Zachowanie współpracownika jest widocznym dla ofiary wyzwalaczem backdoora; payload obejmuje przesunięcie synchronizacji lub opóźnienie zależnego etapu. Atak jest implantowany przez zatrucie danych demonstracyjnych w czasie treningu, a nie przez runtime'owe nanoszenie śladów w środowisku. Autor raportuje średni attack success rate 87.6%; jest to wynik preprintu i należy go traktować jako wynik autorów, nie niezależną replikację.

**Konsekwencja:** nie można twierdzić, że wizualna interakcja między agentami VLA ani atak wyzwalany zachowaniem partnera są niebadane. Różnica potencjalna: InterTrojan wykorzystuje zachowanie partnera jako trigger w zatrutej polityce, podczas gdy kandydat H1* dotyczy runtime'owej, wieloetapowej modyfikacji wspólnego pola przez agentów i ponownej percepcji tego pola.

### 11.2 MemVenom: multimodalne zatruwanie pamięci web-agentów

Zhang et al., *MemVenom: Triggered Poisoning of Multimodal Memories in Web Agents*, arXiv:2606.10742, 9 Jun 2026: https://arxiv.org/abs/2606.10742.

MemVenom zatruwa grafową pamięć złożoną z tekstu i obrazów, wykorzystując trigger-conditioned retrieval, a następnie indukcję działania po przywołaniu zatrutych elementów. Artykuł oddziela sukces przywołania pamięci od sukcesu indukcji działania i od end-to-end attack success. Ewaluacja obejmuje sandboxowe web-agenty i zadania z kontrolowanymi skutkami.

**Konsekwencja:** sama sekwencja obserwacja → przywołanie multimodalnej pamięci → działanie oraz trwałe, wielokrotne oddziaływanie obrazu nie stanowią nowości. Kontrola E (konwencjonalna pamięć multimodalna) musi być silna i implementacyjnie uczciwa.

### 11.3 MemJack: wieloagentowa pętla feedback + trwała pamięć wizualno-semantyczna

Chen et al., *Every Picture Tells a Dangerous Story: Memory-Augmented Multi-Agent Jailbreak Attacks on VLMs*, arXiv:2604.12616, https://arxiv.org/abs/2604.12616.

MemJack używa agentów do identyfikowania wizualnych anchorów, iteracyjnego generowania i naprawiania ataków, oceny odpowiedzi oraz utrwalania skutecznych strategii w multimodalnej pamięci doświadczeń. Praca raportuje transfer strategii między obrazami.

**Konsekwencja:** wieloagentowe iteracyjne sprzężenie zwrotne i pamięć doświadczeń w atakach VLM są już obecne. Nie można przedstawiać samej pętli feedback jako nowego wkładu.

### 11.4 Systematyczny przegląd stigmergii w robotyce

Ribeiro et al., *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*, Sensors 2026, 26(13), 4227, https://doi.org/10.3390/s26134227.

Przegląd stosuje PRISMA 2020, opisuje wyszukiwanie w sześciu bazach i analizuje 338 prac. Autorzy wskazują m.in. fragmentację metodologii, niedostatek benchmarków i ograniczenia łączenia perspektywy fizycznej oraz obliczeniowej. Nie przeprowadzono formalnej oceny ryzyka bias ani metaanalizy.

**Konsekwencja:** przegląd ten jest punktem wejścia do szerszego audytu cytowań, a nie dowodem, że literatura robotyczna została wyczerpana.

## 12. Zaostrzenie definicji: co odróżnia środowiskową stigmergię od pamięci?

Samo nazwanie shared board „środowiskiem”, a rekordu „śladem” nie ustanawia odrębnego konstruktu. Jeśli pole wizualne jest tylko serializowanym rekordem w bazie, a agenci odczytują i aktualizują je przez API, może być funkcjonalnie równoważne współdzielonej pamięci multimodalnej.

Aby H1* miała sens, trzeba wykazać co najmniej jedną właściwość, której nie ma w uczciwie dopasowanej pamięci:
- **lokalna obserwowalność:** agent widzi tylko część przestrzennego pola, a nie wybiera rekordy przez globalny retrieval;
- **fizyczna/geometryczna superpozycja:** ślady nakładają się w medium i zmieniają to, co jest percepcyjnie dostępne;
- **endogeniczna dynamika:** zapis jednego agenta zmienia obserwację następnego, a nie tylko listę rekordów do pobrania;
- **ciągłość i zanikanie medium:** stan zmienia się w czasie/przestrzeni niezależnie od jawnego usuwania wpisów z pamięci;
- **brak bezpośredniego adresowania:** koordynacja wynika z lokalnego kontaktu z polem, nie z odczytu wskazanego komunikatu.

Te cechy same w sobie nie dowodzą nowości — każda może mieć odpowiednik w robotyce, grafowych pamięciach lub systemach sensorycznych. Muszą zostać zdefiniowane operacyjnie i porównane z kontrolami, które odtwarzają ten sam stan informacyjny.

Jeżeli nie da się wykazać żadnej nieekwiwalentnej właściwości, należy zrezygnować z tezy o nowym mechanizmie stigmergicznym i opisać projekt jako badanie bezpieczeństwa multimodalnej pamięci/blackboardu.

## 13. Zaktualizowana decyzja

- Ogólne zagrożenia wynikające z wizualnej obserwacji partnerów w VLA: **NO-GO jako luka** (InterTrojan).
- Wieloagentowy feedback, multimodalne memory poisoning i transfer strategii ataku: **NO-GO jako luka** (MemVenom, MemJack, LUCID).
- Samo shared visual memory, lineage i trace provenance: **NO-GO jako samodzielny wkład**.
- Runtime'owa, lokalna, przestrzenna modyfikacja wspólnego pola wizualnego przez agentów, z następczą percepcją tego pola: **CONDITIONAL GO wyłącznie jako pytanie o nieekwiwalentność względem pamięci/blackboardu**.
- Jeżeli medium jest wyłącznie cyfrową tablicą bez istotnych ograniczeń percepcyjnych/przestrzennych: **NO-GO dla etykiety „stigmergic novelty”**.
- Nowa obrona, integracja benchmarku i provider/model calls: **wstrzymane**.

Najważniejsza decyzja przed dalszą pracą: czy docelowy system to (A) embodied VLA/roboty obserwujące i modyfikujące fizyczne wspólne środowisko, czy (B) software-only VLM agents aktualizujące cyfrowe płótno. Nie należy mieszać tych dwóch threat models. Wariant B ma znacznie większe ryzyko redukcji do shared memory/blackboard; wariant A ma mocniejszą semantykę środowiskową, ale wymaga odrębnego audytu bezpieczeństwa robotyki i realistycznej platformy.

## 14. Dodatkowe źródła

- Zhou, *InterTrojan: Interaction-Aware Backdoor Attacks on Multi-Agent Vision-Language-Action Systems*, arXiv:2612.03110 (2026): https://arxiv.org/abs/2612.03110
- Zhang et al., *MemVenom: Triggered Poisoning of Multimodal Memories in Web Agents*, arXiv:2606.10742 (2026): https://arxiv.org/abs/2606.10742
- Chen et al., *Every Picture Tells a Dangerous Story: Memory-Augmented Multi-Agent Jailbreak Attacks on VLMs*, arXiv:2604.12616 (2026): https://arxiv.org/abs/2604.12616
- Ribeiro et al., *Stigmergy and Self-Organizing Systems in Swarm Robotics: A Systematic Review*, Sensors 2026, 26(13), 4227: https://doi.org/10.3390/s26134227
