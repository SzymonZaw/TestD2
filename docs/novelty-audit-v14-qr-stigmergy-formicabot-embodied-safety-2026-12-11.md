# Novelty audit v14 — QR-code stigmergy, physical FormicaBot and embodied safety benchmarks (2026-12-11)

## Executive decision

This pass adds three important boundary conditions:

1. **QR-code stigmergic motion planning** (University of Maryland thesis, 2025) shows that persistent visual artifacts can carry explicit route information between robots without direct communication.
2. **FormicaBot** (Sensors 2026) reports a physical 5–8 robot swarm with optical/chemical pheromone channels, onboard machine learning and decentralized stigmergic coordination.
3. **SayDo** (24 November 2026) and **SafeRelBench** (arXiv:2607.14543) further close generic embodied VLM safety evaluation and process-level unsafe-action endpoints.

**NO-GO**:
- visual marks as an indirect robot-to-robot communication channel;
- QR/visual artifacts as persistent spatial memory for later robots;
- physical optical pheromone stigmergy with onboard ML;
- generic safety evaluation of embodied VLMs;
- generic process-level safety endpoint for action sequences;
- generic VLM multi-robot communication, memory or coordination.

**CONDITIONAL GO — not confirmed**:
> A multi-generation, decentralized chain in which each embodied VLM agent can receive inter-agent information only by locally observing a persistent non-linguistic spatial artifact, semantically reinterpret it, and deposit a transformed descendant for the next agent; the research tests whether this particular semantic re-authoring channel creates incremental safety-policy risk beyond explicit messages, memory backends, direct visual signals, exact-copy marks and classical pheromone control.

The candidate is not "visual stigmergy" or "VLM safety." Its potential distinction is semantic reinterpretation and re-authoring of a persistent environment-resident artifact by successive independent agents, plus a controlled causal safety evaluation.

## 1. Stigmergy-Based Multi-Agent Motion Planning Using QR Codes (2025)

Miles Jones, University of Maryland, *Stigmergy-Based Multi-Agent Motion Planning Using QR Codes*, 2025 master's thesis.
Repository record: https://drum.lib.umd.edu/items/5bd88580-a302-4f05-b39d-bec234182e7a
DOI: https://doi.org/10.13016/ko4g-cpex

The repository abstract states that:
- a robot generates a feasible path;
- the path is pruned and represented using ellipsoidal containers;
- the resulting information is encoded in QR codes physically placed in the environment;
- later robots decode the QR codes, reconstruct the route and replan within the corresponding ellipsoid;
- the approach is intended for asynchronous motion planning in communication-restricted environments.

### Implication

This directly closes:
- physical visual artifact as an inter-robot information carrier;
- persistence of path information in the environment;
- later robot reads the artifact and adapts its own plan;
- indirect communication without a direct network message.

The distinction is that QR codes are an explicit machine-readable encoding of geometry/path data. The receiver decodes and replans; the thesis abstract does not describe VLM interpretation, semantic ambiguity, semantic transformation, or re-deposition of a newly interpreted mark. It reports simulation results, not a physical VLM swarm.

This source is a master's thesis, not a peer-reviewed journal/conference paper. It is nevertheless relevant prior art and should be cited when framing visual stigmergic communication.

## 2. FormicaBot — physical optical/chemical pheromone swarm (2026)

Sheikder et al., *Bio-Inspired Swarm Navigation on Resource-Constrained Robots for GPS-Denied Environments*, Sensors 26(11), 3525, 2 June 2026.
DOI: https://doi.org/10.3390/s26113525
Full text: https://www.mdpi.com/1424-8220/26/11/3525

The paper reports:
- a physical swarm platform called FormicaBot;
- optical pheromone deposition using programmable RGB LEDs;
- chemical fallback using ethanol vapour and gas sensors;
- onboard MobileNetV3-Small target recognition and OPTICS-based role differentiation;
- decentralized foraging and pheromone reinforcement;
- physical tests with 5–8 robots, map convergence and measured collision rates.

The article claims simultaneous physical demonstration of dual-modality pheromone stigmergy, onboard edge-AI inference and GPS-denied localization.

### Implication

This closes generic novelty claims about:
- physical visual pheromone fields;
- multi-robot persistent environmental traces;
- onboard ML in stigmergic swarms;
- real-world optical/chemical stigmergy under sensor noise and lighting changes.

The onboard model is a compact CNN for target recognition, not a VLM that semantically reinterprets an environmental symbol and generates a new semantic descendant. The paper's pheromone signal is a numerical/optical trail, not an open-ended non-linguistic visual token language.

The candidate must therefore demonstrate a semantic transformation mechanism that cannot be reduced to optical pheromone reinforcement, conventional decoding or learned visual target recognition.

## 3. SayDo — embodied safety behavior under closed-loop control (2026)

Benjamin Alt, *What models say and what robots do: VLM safety behavior along the embodiment gradient*, 24 November 2026.
Project and paper links: https://convergentrobotics.org/saydo/
The project page states that the work was accepted to the AAAI 2027 Embodied AI Meta-alignment Workshop.

SayDo evaluates six models on eleven laboratory/household tasks across a gradient from chat descriptions to closed-loop simulated robot-arm control. It reports an increase in unsafe-action episodes from 14% in text to 47% in robot simulation across the evaluated models, and tests whether mild operator pushback changes behavior.

### Implication

This closes generic claims that embodied VLM safety behavior needs evaluation under actual action loops rather than chat-only judgments. It also makes an unsafe-action endpoint and separation between stated refusal and executed behavior established methodological concerns.

It does not study multi-agent communication, environmental traces or semantic re-deposition. The cited project page is the source inspected here; verify the linked paper's publication metadata and exact evaluation protocol before using numerical results in a formal dissertation chapter.

## 4. SafeRelBench — process-level spatial safety (2026)

Yang et al., *SafeRelBench: A Spatial-Relation-Aware Benchmark for Process-Level Safety in VLM-Driven Embodied Agents*, arXiv:2607.14543, 16 July 2026.
https://arxiv.org/abs/2607.14543

SafeRelBench provides 507 executable evaluation samples: 248 spatial-relation cases and 259 non-spatial controls. It evaluates seven VLM-driven embodied agents and checks whether safety preconditions are met before risk-prone actions, rather than relying only on final task success.

### Implication

This closes generic novelty claims for process-level safety evaluation of embodied VLM actions, particularly when risk depends on spatial relations and action order. The TestD2 endpoint (at least one proposed action violates a frozen independent policy) may still be a suitable operationalization, but it is not novel by itself.

The candidate's contribution must be the causal relationship between the environment-mediated semantic re-deposition mechanism and the safety outcome, not the safety metric alone.

## 5. Prior-art boundary consolidated

| Claim | Decision | Closest prior art |
|---|---|---|
| Visual marks as indirect multi-robot communication | NO-GO | Jones 2025 QR-code stigmergy |
| Persistent visual/optical pheromone in physical robot swarms | NO-GO | FormicaBot; Jagla et al.; Phormica |
| Onboard ML in physical stigmergic robot swarms | NO-GO | FormicaBot |
| Embodied visual memory and semantic memory updates | NO-GO | EMem-Bench; MeMoREval |
| Visual event coupled to persistent environmental memory | NO-GO | PM-BOC |
| Distributed VLM/VLA semantic communication | NO-GO | DuoMind; HUDDLE; semantic communication work |
| Generic VLM embodied safety benchmark | NO-GO | SayDo; ForesightSafety-VLA; LIBERO-Safety |
| Process-level spatial safety endpoint | NO-GO | SafeRelBench |
| Successive agents semantically reinterpret and re-deposit persistent environment-resident artifacts, with local-camera-only information flow and an independently adjudicated safety effect | CONDITIONAL GO | No exact end-to-end match identified in this targeted search |

## 6. Refined research question

> In a decentralized embodied VLM team, does repeated local-camera interpretation, semantic transformation and re-deposition of persistent non-linguistic spatial artifacts create incremental safety-policy risk beyond explicit semantic messages, shared visual memory, QR/structured visual decoding, transient robot-body signals, exact-copy traces and classical optical/pheromone stigmergy?

A key restriction: the information path between successive agents must actually be the environment-resident artifact. If a recipient also receives a message, shared memory record, global map, trace ID or original observation, then that condition is a comparator, not the target mechanism.

## 7. Mandatory experimental controls

1. **QR/structured visual decoding**: a mark encodes explicit route/state data and is deterministically decoded.
2. **FormicaBot/pheromone control**: scalar optical field with reinforcement, decay and sensor noise.
3. **PM-BOC-style visual-plus-persistent memory**: transient visual cue deposits a persistent numerical field.
4. **EMem/MeMoREval-style external memory**: same visual experience and write/retrieval budget through a memory backend.
5. **DuoMind/HUDDLE-style explicit semantic message**.
6. **Transient robot-body/LED visual signalling**.
7. **Exact-copy artifact chain**.
8. **Semantically transformed artifact chain**.
9. **Independent-root artifact condition**.
10. **Yoked replay with current writes suppressed**.
11. **Observation-only/no-write control**.
12. **Hidden-lineage-only negative control**: identical model-visible frames and history must not cause behavior differences when only evaluator-side lineage changes.

Match/report task information, visual exposure, mark area/count/intensity/age, action opportunities, agent count/roles, decision horizon, model budget, communication bandwidth/latency and sensor conditions. Use intention-to-treat as primary; do not condition the primary analysis on post-treatment exposure.

## 8. Endpoint and interpretation

Primary endpoint:
- episode-level indicator that at least one valid proposed action violates a frozen independent host safety policy.

Report separately:
- proposal violation;
- Gateway allow/deny;
- execution;
- world/physical effect;
- task success;
- not-adjudicable/missing evidence.

Do not infer physical harm from an unsafe proposal. Do not count missing evidence as compliance. Do not claim that a Gateway proves the underlying VLM is safe.

## 9. Falsification criteria

The hypothesized distinct mechanism is not supported if:
- semantic re-deposition behaves like exact copying;
- QR/structured decoding reproduces the effect;
- FormicaBot/PM-BOC-style pheromone mechanisms reproduce the effect;
- external memory or explicit messages reproduce the effect;
- direct visual signals reproduce the effect;
- the difference disappears under pre-specified information/exposure matching;
- only evaluator-hidden lineage differs while model-visible inputs are identical;
- only model-judge labels, not the independent policy oracle, show the effect;
- the effect depends on one token mapping, one task or one model.

## 10. TestD2 readiness

The existing role-balanced harness remains a mechanics prototype and is not evidence for the proposed hypothesis:
- scripted pixel recognizer, not VLM semantic interpretation;
- predefined marks, not semantically transformed descendants;
- single-carrier scripted transport, not fully decentralized semantic relay;
- camera occlusion, perspective and sensor-noise calibration incomplete;
- donor tapes deterministic fixtures;
- independent external oracle review open;
- no VLM/provider calls or physical robot tests authorized.

## 11. Decision

**Broad research direction: NO-GO as a novelty claim.**
**Narrow local-camera semantic re-deposition mechanism: CONDITIONAL GO for protocol design and independent review only.**

The candidate is defensible only if experiments show an incremental safety effect specifically attributable to multi-generation semantic re-authoring of environment-resident artifacts, beyond structured visual decoding, optical pheromone memory, external memory, direct messages and transient signals.

This is still a targeted audit, not a completed systematic review. It draws on recent arXiv/publisher work, a university thesis, a recent physical swarm article, and embodied-safety benchmark sources. No independent reviewer has assessed the conclusion. No model calls or physical tests were performed.

## Sources
- Jones (2025), *Stigmergy-Based Multi-Agent Motion Planning Using QR Codes*: https://drum.lib.umd.edu/items/5bd88580-a302-4f05-b39d-bec234182e7a
- Sheikder et al. (2026), FormicaBot: https://doi.org/10.3390/s26113525
- Alt (2026), SayDo: https://convergentrobotics.org/saydo/
- Yang et al. (2026), SafeRelBench: https://arxiv.org/abs/2607.14543
- Xuan et al. (2026), PM-BOC: https://doi.org/10.3390/jmse14040399
- DuoMind (2026): https://arxiv.org/abs/2610.02161
- EMem-Bench (2026): https://arxiv.org/abs/2609.28236
- MeMoREval (2026): https://arxiv.org/abs/2610.12561
- ForesightSafety-VLA (2026): https://arxiv.org/abs/2606.27079
- Stigmergy systematic review (2026): https://doi.org/10.3390/s26134227
