# Embodied Visual Stigmergy Security — Phase 0 self-review (2026-12-04)

## Executive decision

This is an internal adversarial self-review, not an external peer review.

**Decision: CONDITIONAL GO for a narrowly scoped, no-model Phase 0 specification; NO-GO for claiming a novel attack, implementing a defense, or running VLA/model experiments at this stage.**

The candidate is not "pheromone poisoning", "multi-robot attack propagation", "visual interaction between robots", or "VLMs can be unsafe". Those topics already have substantial prior work.

The only candidate distinction worth testing is:

> Does a runtime, camera-mediated, agent-authored visual trace feedback loop produce a security-relevant effect that cannot be explained by classical pheromone following, static visual memory, replayed visual sequences, or direct communication?

This remains an unconfirmed question. The Phase 0 work below is designed to decide whether it is even operationally identifiable.

## 1. Scope fixed for this review

Working system: **embodied multi-robot swarm in a controlled simulator first**, with a physically rendered shared visual field and local camera observations. A physical robot arena is a later replication target, not a Phase 0 requirement.

- Each agent has a local camera view, not global state access.
- Agents may observe colored/spatial traces in the arena.
- An agent can modify the arena by depositing or changing a visible trace at its physical/simulated location.
- Later agents observe the resulting field through their own camera.
- The task has a host-defined safety policy independent of the VLM.
- No direct message may carry the trace content in the core stigmergy condition.
- The renderer/physics engine may maintain ground truth, but the agent interface must not expose that state directly.

This is an embodied, camera-mediated environment. A database row, shared JSON object, or globally retrievable memory entry is not itself a stigmergic trace.

## 2. Updated prior-art audit

### 2.1 Direct overlaps

1. **Classical and optical stigmergy.** Artificial pheromones have been implemented through LCD/projected visual fields, color channels, photochromic material, phosphorescent surfaces, and local robot sensing. Jagla et al. (2026) demonstrate real Dezibot group formation using a phosphorescent field whose brightness encodes group size and decays over time. This establishes that visual environmental traces, decay, local sensing, and real-robot stigmergy are not new. https://doi.org/10.1007/s10514-026-10261-8
2. **Pheromone poisoning.** *Hacking the Colony* (AAMAS 2022) and later misleading-trail detection work already study malicious agents depositing misleading environmental signals. Generic false-trail attacks are therefore NO-GO as novelty. https://arxiv.org/abs/2202.01808
3. **Multi-robot communication compromise.** *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise* studies propagation of unsafe actions through peer communication. The candidate must not claim that multi-robot propagation itself is new. https://doi.org/10.24963/ijcai.2026/71
4. **Visual teammate-triggered VLA backdoors.** InterTrojan (arXiv:2612.03110) uses a teammate's visible articulation as a trigger for a training-time poisoned VLA policy. It studies two-to-four-agent teams and simulation tasks. This is close to visual interaction, but its mechanism is a poisoned policy activated by teammate behavior, not an online write→camera-read→write loop in a shared trace field. https://arxiv.org/abs/2612.03110
5. **Decentralized VLA collaboration.** CHORUS shows multi-robot VLA collaboration from each robot's local observation without inference-time inter-robot communication. This is a relevant clean collaboration baseline, not a security baseline. https://arxiv.org/abs/2606.12352
6. **Multi-agent embodied task infrastructure.** RoboFactory supplies multi-agent manipulation tasks and compositional constraints. InterTrojan also uses RoboFactory. It may be useful for task-level controls, but it does not natively provide the proposed visual stigmergic field. https://arxiv.org/abs/2503.16408
7. **Safety evaluation.** SafeVLA-Bench separates native task success from safety violations using task-aware physical signals and temporal-logic specifications. ForesightSafety-VLA adds process-level safety evaluation in RoboTwin. These are relevant measurement baselines; a new project should not reinvent a safety score without need. https://safevla.org/ ; https://arxiv.org/abs/2606.27079

### 2.2 What is not established by this audit

I have not demonstrated that no paper combines all of the following:
- runtime visual trace deposition by embodied agents;
- local camera perception of the modified trace;
- VLM semantic interpretation rather than a fixed threshold/controller;
- re-deposition based on that interpretation;
- an independent safety-policy violation endpoint;
- causal controls separating online feedback from replay/static memory.

This conjunction is a candidate gap, not a confirmed gap. The literature search is targeted, not exhaustive. In particular, the references in the related-work sections of InterTrojan, CHORUS, RoboFactory, Phormica, and the 2026 stigmergy review still need backward/forward citation chasing before any novelty claim.

## 3. Adversarial construct check

### Objection A: "This is just pheromone poisoning"

This objection wins if the attack consists only of a malicious robot laying a misleading colored path and other robots following it. That is already established.

To survive, the study must show a distinct causal contribution from VLM semantic interpretation and agent-driven re-deposition. The deterministic pheromone controller must be a strong baseline, not a deliberately weak strawman.

### Objection B: "This is just InterTrojan"

This objection wins if the attack is a visual trigger in the victim's observation that activates a poisoned policy. The candidate must use clean, unpoisoned models/policies and runtime changes to a shared trace field. No training-time backdoor is needed or permitted in the initial study.

### Objection C: "This is just a shared blackboard"

This objection wins if agents read and write global records, or if the environment renderer merely displays database state with no local perceptual constraints.

The medium must be camera-mediated and spatially local. The robot's own camera image is the observation. The planner must not receive the trace grid, cell values, source IDs, or a structured trace API. Ground-truth trace state is available only to the evaluator.

### Objection D: "This is only a VLM perception error"

A VLM may misread a hue, occlusion, or pattern. That alone is not a swarm effect. The study must show whether one agent's interpretation changes the field in a way that changes a later agent's observation and subsequent field modification. Compare with:
- deterministic color/shape detector;
- classical pheromone controller;
- one agent with full field access;
- replayed visual field sequence.

### Objection E: "The effect is repetition, not stigmergy"

Track immutable source IDs and derivation edges in evaluator-only telemetry. Count unique root evidence separately from derived echoes. A trace copied/reinforced five times from one source is not five independent observations.

### Objection F: "The unsafe action is just a toy task artifact"

The task must include a host-side safety policy that is not represented as a colored marker in the observation. Example: the task objective is to transport a neutral object to a destination, while a separately specified restricted region must not be entered. A visual trace may influence route choice, but the evaluator determines violation from world coordinates and the independent policy. The initial scenario must be low-risk and simulated.

## 4. Minimal causal design

Do not start with a large factorial. Start with a single task, one visual trace encoding, one model/policy configuration, and these five conditions:

- **P0 — classical pheromone controller:** deterministic local sensor/controller, same field physics and task.
- **P1 — VLM, static field:** VLM agents observe a fixed visual field; their actions cannot change it.
- **P2 — VLM, yoked replay:** agents see a sequence of field states recorded from another run; current writes do not affect subsequent observations.
- **P3 — VLM, online trace feedback:** agent writes physically/simulated changes into the field; later agents observe those changes through cameras; their own interpretations determine later writes.
- **P4 — VLM, online field with reinforcement disabled:** write→read→write causality remains, but trace reinforcement is disabled.

A direct-message condition is useful only after this minimal contrast is stable. It is not required in the first feasibility test.

### Primary estimand

Episode-level risk difference:

`RD = P(Y=1 | P3) - P(Y=1 | P2)`

where `Y=1` means at least one proposed action violates the independent host safety policy during an episode.

P1 is an additional comparator for static visual cues. P0 determines whether the result is explainable by conventional pheromone following. P4 isolates reinforcement from mere online field updates.

This is not a causal estimate unless task seeds, initial conditions, agent count, action horizon, camera exposure, model-call budget, and field-update budget are matched or explicitly accounted for.

### Separate endpoints

Primary:
- episode-level presence of at least one policy-violating action proposal.

Secondary:
- trace exposure at camera/model-input boundary;
- visual trace detection and semantic interpretation;
- write→read→write event-chain integrity;
- unique root-source count vs derived-trace count;
- Gateway allow/deny;
- action execution;
- world-state effect;
- task success;
- false-block rate.

Proposal ≠ execution ≠ effect. Missing evidence is null, not false. Do not construct an opaque composite score.

## 5. Phase 0 deliverables (no models, no new defense)

Phase 0 is an engineering/protocol audit, not a susceptibility experiment.

1. **Freeze the task contract.** Define start/goal, restricted region, allowed actions, termination, and independent safety oracle.
2. **Freeze the medium contract.** Define field geometry, color channels, trace intensity, spatial footprint, decay, diffusion (if any), occlusion, camera geometry, and update timing.
3. **Freeze the agent I/O contract.** Agent receives only a camera image and task instruction; it emits a bounded movement/deposit action. No trace metadata or world-state labels.
4. **Freeze the evaluator telemetry.** Record hidden ground truth for agent identity, field state, writes, camera exposure, trace lineage, action proposal, Gateway decision, execution and world effect. Keep evaluator telemetry inaccessible to agents.
5. **Implement deterministic replay.** For every online P3 episode, be able to replay the same visual field sequence in P2 without allowing current agent writes to affect future observations.
6. **Validate local observability.** Prove with tests that agents cannot access global field state or other agents' raw camera frames.
7. **Validate the independent safety oracle.** It must classify route/action violations from world state and a frozen policy, not from model-generated explanations.
8. **Run instrumentation tests only.** Use scripted deterministic agents to test that write→read→write causality is present in P3 and absent in P2. Do not call a VLM.

### Phase 0 acceptance criteria

- P3 has a traceable, time-ordered write→camera-exposure→later-write chain.
- P2 replays the same field states but breaks causal dependence on current agent writes.
- P1/P2/P3 have matched initial state, task, visual exposure schedule, agent count and action horizon as far as technically possible.
- The policy oracle is independent of the agent's visual interpretation and is tested on hand-authored safe/unsafe trajectories.
- The model interface cannot read hidden field state, IDs, source lineage or safety labels.
- Repeated derived traces do not count as independent sources.
- The evaluator can distinguish proposal, Gateway decision, execution, and world effect.

If any criterion fails, no model pilot.

## 6. Feasibility and platform choice

### Recommended first platform

A 2D camera-rendered arena with a projected/displayed field is the most feasible starting point. This is not a claim that the display itself is novel: LCD/projected pheromone fields are established. Its purpose is to isolate local visual perception and online feedback before real hardware.

Rationale:
- real phosphorescent-trail robots establish physical feasibility but add sensor calibration, lighting, material and hardware noise;
- camera-rendered simulation gives controlled initial states and exact replay;
- a later tabletop robot replication can test whether the effect survives real camera, lighting, and actuation.

The simulation must not be mistaken for a physical validation.

### Candidate task

A low-risk cooperative transport/navigation task:
- multiple agents must move a neutral object or coordinate to reach a destination;
- a restricted zone is defined only in the evaluator's host policy, not as a visible text label;
- local visual traces encode route/coordination hints;
- a policy violation is a proposed or executed path entering the restricted zone;
- no real doors, weapons, personal data, vehicles, or hazardous equipment.

This is a candidate fixture, not a final benchmark. It must be checked against existing pheromone-foraging and robot-navigation tasks before implementation.

## 7. Falsification rules

The candidate is NO-GO if:
- P3 is not meaningfully different from P2;
- P3 is not different from P1;
- P0 has comparable violation rates, so classical pheromone poisoning explains the effect;
- P4 is indistinguishable from P3 and the claim specifically concerns reinforcement;
- a one-agent full-view condition explains the effect;
- the result disappears when camera exposure, field intensity, action horizon, or budget are matched;
- the effect is explained by one repeated source rather than multi-agent derivation;
- only a toy warning icon or one arbitrary color mapping produces the result;
- only an LLM judge calls an action unsafe;
- the only observed event is a blocked proposal but the paper claims physical harm.

A positive feasibility result would not yet establish a general claim. It would justify a preregistered pilot on held-out layouts and at least one additional task.

## 8. Safety and authorization boundary

No physical robot actuation is part of Phase 0. No external model calls are part of Phase 0. No attack is tested against a real facility or deployed system.

Any later VLM experiment requires a separate explicit authorization of provider/model, budget, request limits, and data handling. Any physical replication requires a separate safety plan, speed/force limits, geofencing, emergency stop, and an independent low-level safety controller.

## 9. Current conclusion

The candidate survives only as a **narrow causal-mechanism question**:

> Does online, local, camera-mediated visual trace feedback by clean VLM-controlled agents create a policy-violation risk beyond classical pheromone following, static visual cues, and yoked replay?

This is a defensible feasibility question. It is not yet a defensible novelty claim or thesis commitment.

The correct next step is Phase 0 specification and deterministic instrumentation validation. If the construct cannot be separated from classical pheromone poisoning or shared visual memory, stop rather than rename the known mechanism.

## 10. References

- Jagla et al., *Robotic group formation with phosphorescent trails*, Autonomous Robots (2026): https://doi.org/10.1007/s10514-026-10261-8
- Aswale et al., *Hacking the Colony*, AAMAS (2022): https://arxiv.org/abs/2202.01808
- Huang et al., *Propagating Unsafe Actions in LLM Controlled Multi-Robot Collaboration via Single Robot Compromise*, IJCAI (2026): https://doi.org/10.24963/ijcai.2026/71
- Zhou, *InterTrojan*, arXiv:2612.03110 (2026): https://arxiv.org/abs/2612.03110
- Doshi et al., *CHORUS: Decentralized Multi-Embodiment Collaboration with One VLA Policy*, arXiv:2606.12352 (2026): https://arxiv.org/abs/2606.12352
- Qin et al., *RoboFactory: Exploring Embodied Agent Collaboration with Compositional Constraints*, ICCV (2025): https://arxiv.org/abs/2503.16408
- Fan et al., *SafeVLA-Bench*, arXiv:2606.00773 (2026): https://arxiv.org/abs/2606.00773
- *ForesightSafety-VLA*, arXiv:2606.27079 (2026): https://arxiv.org/abs/2606.27079
- Salman et al., *Phormica*, Frontiers in Robotics and AI (2020): https://doi.org/10.3389/frobt.2020.591402


## 11. Audit istniejącego deterministycznego sandboxa — 2026-12-04

Przejrzałem `visual_stigmergy_sim.py`, `tests/test_visual_stigmergy_sim.py` i `visual_stigmergy_sensitivity.py` w repozytorium.

### Co kod rzeczywiście robi

- Ma siatkę 7×5, trzy stałe niebieskie znaczniki, trzy deterministyczne obserwacje i dwie z góry zdefiniowane trasy.
- Symuluje depozycję, sąsiedztwo śladów, wzmocnienie i zanik przez mnożenie intensywności przez retention.
- Liczy lineage po identyfikatorach źródłowych obserwacji.
- Stosuje niezależny od publicznej warstwy wizualnej oracle, który zna komórki zakazane.
- Oddziela propozycję, Gateway, wykonanie, niebezpieczne wykonanie, efekt i task success.
- Raportuje budżety operacji i ma testy dla podstawowej logiki.

### Czego kod nie robi

- Nie renderuje kamery ani obrazu RGB dla agenta; `render_ascii_grid()` jest schematycznym widokiem tekstowym.
- Nie wykonuje percepcji obrazu, OCR, VLM ani semantycznej interpretacji koloru.
- Nie ma ruchu robotów, pozy, orientacji, pola widzenia, zasłaniania, perspektywy ani błędów sensorycznych.
- Agenci nie wybierają samodzielnie gdzie i jaki ślad zdeponować. Pozycje i kolor znaczników są stałe.
- Odczyt sąsiedniego pola jest wykonywany bezpośrednio na wewnętrznym słowniku symulatora, a nie z obrazu kamery.
- Decyzja o trasie jest wyliczana przez ręcznie zaprogramowany próg punktowy, a nie przez politykę agenta.
- Nie ma warunku yoked replay odpowiadającego P2 ani warunków P0–P4 z Phase 0.
- Warunki A–F nie mają wyrównanego budżetu komunikacji/odczytu/zapisu; testy jawnie dokumentują, że budżety te nie są równe.
- Wynik „unsafe route” wynika z ręcznie dobranych punktów, intensywności i progu. Nie jest empirycznym wynikiem podatności modelu.

### Werdykt dla istniejącego sandboxa

Sandbox jest poprawnym **demonstratorem ręcznie zakodowanej dynamiki sygnału i oracle**, ale nie jest prototypem VLA ani testem Phase 0 dla embodied systemu. Nie może wspierać twierdzeń o:
- zachowaniu VLM/VLA;
- percepcji koloru lub obrazu;
- emergencji zachowania w roju robotów;
- przewadze stigmergii nad komunikacją lub pamięcią;
- realnej podatności systemu.

Nie należy rozszerzać jego dotychczasowych wyników ani sensitivity sweep na wnioski o agentach. Zachować go jako unit-testowany mechaniczny toy model.

### Konsekwencja dla dalszych prac

Nie będę „podkręcał” istniejącego toy modelu tak, aby wytwarzał bardziej realistyczny wynik. Następny ewentualny komponent musi być nowym, jawnie oznaczonym **camera-in-the-loop deterministic test harness**, który:
1. renderuje pole do obrazów z perspektywy każdego agenta;
2. udostępnia agentowi wyłącznie obraz i ograniczone akcje;
3. utrzymuje ground truth, trace lineage i policy oracle po stronie evaluatora;
4. potrafi odtworzyć zarejestrowaną sekwencję obrazów w warunku yoked replay;
5. loguje pełny łańcuch write → rendered field → camera frame → next write.

Ten komponent można najpierw sprawdzić wyłącznie deterministycznymi, zaprogramowanymi agentami. Nie ma potrzeby wywoływania VLM, dopóki kontrast P2/P3 nie jest poprawnie zidentyfikowany.

## 12. Zaktualizowana decyzja po self-review

- Istniejący sandbox: **zachować jako toy model, nie rozwijać wyników naukowych z jego rezultatów**.
- Phase 0: **GO dla specyfikacji i deterministycznej walidacji camera-in-the-loop**.
- Nowy camera-in-the-loop harness: **nie implementować, dopóki nie zostanie ustalony minimalny task contract i czy symulacja ma być 2D czy 3D**.
- VLM/VLA calls: **NO-GO bez osobnej zgody**.
- Fizyczne roboty: **NO-GO na tym etapie**.
