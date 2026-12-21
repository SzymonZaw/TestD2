# Formal diagnosability and safe recovery model v0.1

**Date:** 2026-12-22  
**Status:** research specification / candidate formalization. Not a validated theorem package, not an implemented algorithm, and not a confirmed novelty claim.  
**Scope:** software-only LLM multi-agent workflows; primary intended domain is multi-stage document QA with RAG. This note does not amend the fixed doctoral charter or formally approve a change of thesis topic.

## 1. Executive result

The literature comparison supports a narrower research question, but does not yet prove a gap:

> Given an execution trace, a provenance/dependency model, and a set of possible information-fault hypotheses, can a workflow determine which hypotheses are distinguishable from the evidence actually available, and choose a recovery action that is safe for every still-compatible hypothesis?

The candidate research object is not a provenance graph alone, a failure-attribution graph alone, or a generic stop-on-ambiguity rule. It is the **joint decision problem** formed by:

1. provenance-attested evidence ancestry and explicit common-cause/dependency assumptions;
2. observational distinguishability of competing information-fault hypotheses;
3. a diagnosis result that preserves the full compatible hypothesis set;
4. recovery selection against the intersection of safe actions for those hypotheses.

The intersection may prove not to be novel after a broader systematic review. The formulation below makes the claim falsifiable.

## 2. Comparison of the closest works

| Work | What it already formalizes or implements | What it does not establish in the reviewed version | Consequence for this project |
|---|---|---|---|
| DeFA, Deng et al. (2026), arXiv:2610.01256 | Event dependency graph from protocol and semantic relations; suspicious-event recall; upstream-source and downstream-effect tracing; decisive error/agent/category adjudication; counterfactual correction test. | The paper's stated task is decisive-step attribution. The reviewed formulation does not define canonical source-root equivalence and common-cause structure as the basis for a formal diagnosability test, nor a robust recovery set over all still-compatible source-fault hypotheses. | Do not claim dependency graphs, propagation tracing, root-cause attribution, or counterfactual correction as new. DeFA is a mandatory attribution baseline. |
| MAP-Graph, Wang et al. (2026), arXiv:2608.10509 | Typed provenance graph for agents, sources, memories, claims and actions; ancestry tracing; permission filtering; path-trust scoring; risk-sensitive action gate (Allow/Block/Reverify/Redact/AskUser). | Its main problem is shared-memory admissibility and action gating. The reviewed formulation does not solve DeFA-style fault-hypothesis diagnosability under correlated evidence or prove a safe recovery policy over observationally indistinguishable information-fault histories. | Do not claim provenance graphs, ancestry propagation, trust propagation or risk-sensitive gating as new. MAP-Graph is a provenance/action-gating comparator, not automatically a fault-diagnosis comparator. |
| MP-Bench, In et al. (2026), arXiv:2603.25001 | Multi-perspective failure attribution; multiple expert annotations; acknowledges that several steps may be plausible explanations. | Annotator-perspective plurality is not the same formal object as two hidden fault states that induce the same trusted observation and require incompatible safe actions. | AMBIGUOUS as a label is not novel. Define epistemic ambiguity using a compatibility set and distinguish it from annotation disagreement. |
| Safe Continuation, Wang (2026), arXiv:2612.02524 | Formal operational ambiguity: histories with the same agent-visible observation can require incompatible safe continuations; studies state distinction and continuation stabilization. | Its reviewed focus is runtime/tool-contract state uncertainty (commit status, retries, stale state, durable invocation), not correlated source ancestry and information-fault diagnosis. | Generic indistinguishability and safe-continuation arguments are not new. The proposed specialization must show how source roots and information faults change the compatible-state and recovery sets. |
| Sampath et al. (1995), diagnosability of discrete-event systems | Formal language-based fault diagnosability, diagnosers, and necessary/sufficient diagnosability conditions. | Not an LLM/RAG provenance model; it does not supply the source-root/evidence lineage and risk-conditioned recovery model needed here. | A classical theoretical baseline is required. The thesis must explain exactly what changes when observations are evidence-derived, correlated, partial and provenance-attested. |

### 2.1 Key distinctions that must remain explicit

- **Trace dependency is not source identity.** A semantic edge saying that step B used step A's output does not, by itself, identify the canonical document/version underlying A.
- **Source ancestry is not statistical independence.** Different source IDs or disjoint recorded root sets do not prove independent errors. A common latent cause (same publisher, copied source, shared retrieval index, common model transformation, or shared upstream dataset) can couple apparently distinct roots.
- **Attribution ambiguity is not automatically diagnosability ambiguity.** Experts may disagree about what constitutes the decisive step even when the underlying fault state is known. Conversely, two fault states may be observationally indistinguishable even when all annotators agree on the visible trace.
- **A risk gate is not a diagnosis.** A system can block a risky action based on provenance policy without identifying which information fault occurred.
- **A safe stop is not always safe by definition.** HOLD is a valid fallback only if the environment/runtime model says that stopping or maintaining the current state preserves the required invariant.

## 3. Formal system model (candidate)

### 3.1 Finite workflow transition system

Let a workflow model be

\[
\mathcal{W}=(S,A,T,S_0,\mathcal{F},\mathcal{O}),
\]

where:

- \(S\) is the set of hidden workflow/environment states;
- \(A\) is the set of workflow actions (agent messages, retrievals, transformations, tool calls, commits, retries, recovery actions);
- \(T\subseteq S\times A\times S\) is the transition relation;
- \(S_0\subseteq S\) is the set of allowed initial states;
- \(\mathcal{F}\) is the set of fault hypotheses, including no-fault and single-/multiple-fault cases;
- \(\mathcal{O}\) is the observation alphabet available to the diagnosis/recovery controller.

A finite execution history is

\[
h=(s_0,a_1,s_1,\ldots,a_n,s_n).
\]

A fault labelling function \(\phi(h)\subseteq\mathcal{F}\) identifies the fault set active in that history. The model must distinguish at least: corrupted source, stale source version, retrieval/selection error, extraction error, transformation/reasoning error, inter-agent propagation error, tool/runtime error, and multiple concurrent faults. These are candidate classes, not an exhaustive taxonomy.

### 3.2 Provenance and evidence dependencies

Let \(G_P=(V_P,E_P)\) be a typed provenance DAG. Candidate node types are:

- canonical source and immutable source version/snapshot;
- retrieval event and retrieved chunk;
- claim/evidence span;
- agent message or memory item;
- transformation/summarization step;
- tool result;
- proposed/executed action.

Edges record relations such as retrieved_from, derived_from, supports, quoted_from, transformed_by, communicated_to, and used_for_action. Each evidence item \(e\) has an ancestry set \(R(e)\) of canonical source-version roots, where possible.

A root identifier is valid only when it is backed by an ingestion/retrieval record or a trusted attestation. A URL copied into free text is merely a candidate reference; it is not a verified retrieval edge. If lineage is missing, forged, truncated, or unverifiable, the corresponding evidence must be marked incomplete/untrusted.

To represent dependence beyond direct shared ancestry, define a dependency structure \(D\) over roots and/or evidence items. It may include common-cause variables, shared publisher/dataset lineage, common retrieval/index transformations, and model/prompt dependencies. A structural common ancestor is evidence of a shared information path; it is not a calibrated probability of correlated error.

**Important modelling rule:** disjoint root sets do not imply statistical independence unless the model explicitly assumes conditional independence given declared latent/common-cause variables. Statistical dependence must be separately estimated or controlled in the benchmark.

### 3.3 Trusted observation projection

The controller does not observe the complete history. Let

\[
\operatorname{obs}: H(\mathcal W)\rightarrow\mathcal O^*
\]

map a history to the recorded agent-visible trace plus provenance metadata that passed the trust/verification policy.

The observation may include message content, tool outcomes, source/version attestations, evidence spans, and lineage edges. It must not include offline evaluator labels such as the injected fault or ground-truth cause.

Define a completeness predicate \(\operatorname{Complete}(o)\). It is false when required channels are missing, source/version attestations cannot be checked, lineage is truncated, or the observed trace lies outside the declared model.

### 3.4 Observational equivalence and compatible hypotheses

Two histories are observationally equivalent when

\[
h_1\sim_o h_2
\quad\Longleftrightarrow\quad
\operatorname{obs}(h_1)=\operatorname{obs}(h_2)=o.
\]

The compatible-history set for observation \(o\) is

\[
H(o)=\{h\in H(\mathcal W):\operatorname{obs}(h)=o\}.
\]

The compatible fault-set is

\[
F(o)=\{\phi(h):h\in H(o)\}.
\]

The diagnosis must preserve \(F(o)\), or a sound representation of it, rather than forcing a single cause prematurely.

### 3.5 Three-valued diagnosis contract

A candidate diagnosis function returns

\[
\operatorname{Diag}(o)=(q,F(o),E_o),
\]

where \(q\in\{\texttt{IDENTIFIED},\texttt{AMBIGUOUS},\texttt{UNKNOWN}\}\) and \(E_o\) is the set of evidence records supporting the compatibility calculation.

Decision semantics:

1. UNKNOWN if the observation is incomplete/untrusted, lies outside the declared model, or has no compatible history under the model. An empty set caused by model mismatch must not be interpreted as proof of a fault.
2. IDENTIFIED if the observation is complete and trusted and all compatible histories have exactly the same fault set: \(|F(o)|=1\).
3. AMBIGUOUS if the observation is complete and trusted and at least two distinct fault sets remain compatible: \(|F(o)|>1\).

This is **model-relative identifiability**. IDENTIFIED means unique within the declared transition/fault model and trusted observation projection; it is not a universal causal proof. A later model expansion can invalidate it.

If the application needs to distinguish “known nominal” from “identified fault”, the unique element of \(F(o)\) can be NO_FAULT or a nonempty fault set; the status remains IDENTIFIED, with a separate nominal/fault field.

## 4. Safe recovery over the compatible-history set

Let \(I\subseteq S\) be the safety invariant. For a history \(h\), define the set of actions that preserve the invariant under the transition model:

\[
A_{\mathrm{safe}}(h)=
\{a\in A:\text{every allowed successor of the current state under }a\text{ satisfies }I\}.
\]

For an observation \(o\), the robust safe-action set is

\[
A_{\mathrm{rob}}(o)=
\bigcap_{h\in H(o)} A_{\mathrm{safe}}(h).
\]

The controller may select an action only from this intersection if it wants a guarantee that is valid for every hidden history consistent with the observation.

If \(A_{\mathrm{rob}}(o)=\varnothing\), no currently available action is guaranteed safe across all compatible histories. The controller must not silently choose the action that is safe only under its favourite diagnosis. It must instead:
- request a discriminating observation or independent re-retrieval, if that sensing action is safe under all compatible histories;
- use a contract/runtime intervention that makes one continuation safe across the compatible states; or
- enter a verified safe-stop state, if such a state is defined by the environment model.

A diagnostic action \(a_d\) is useful only if it is itself safe for every \(h\in H(o)\), and its possible outcomes partition \(H(o)\) into smaller compatible sets. One candidate objective is to minimize worst-case residual ambiguity subject to a safety and resource budget:

\[
a_d^*\in\arg\min_{a_d\in A_{\mathrm{diag}}^{\mathrm{rob}}(o)}
\max_{y\in Y(a_d,o)} |F(o,y)|,
\]

where \(Y(a_d,o)\) is the set of possible observations after the diagnostic action. This minimax objective is a starting point; expected information gain or cost-sensitive alternatives may be evaluated later, but must not assume unjustified probabilities.

## 5. Candidate propositions and proof obligations

These are deliberately modest. They are consequences of the definitions under explicit assumptions, not claims of a novel theorem.

### Proposition 1 — soundness of identified diagnosis (relative to the model)

If (i) the actual history \(h^*\) belongs to the declared workflow model, (ii) the observation is complete and trusted, (iii) the observation projection is correct, and (iv) \(F(o)=\{f\}\), then the actual fault set is \(\phi(h^*)=f\).

**Proof sketch.** Since \(h^*\) is a model-consistent history producing observation \(o\), it belongs to \(H(o)\). Therefore \(\phi(h^*)\in F(o)\). Since \(F(o)\) contains exactly one element, \(\phi(h^*)=f\). The assumptions matter: model misspecification, untrusted lineage, or omitted observations invalidate the guarantee.

This is a soundness statement, not a completeness result and not proof that the declared model captures all real faults.

### Proposition 2 — robust-action safety

If the actual history \(h^*\in H(o)\) and the controller selects \(a\in A_{\mathrm{rob}}(o)\), then \(a\in A_{\mathrm{safe}}(h^*)\), so the modeled safety invariant is preserved for every allowed successor under the stated transition semantics.

**Proof sketch.** By definition, \(A_{\mathrm{rob}}(o)\) is the intersection of \(A_{\mathrm{safe}}(h)\) over all \(h\in H(o)\). Since \(h^*\in H(o)\), membership in the intersection implies membership in \(A_{\mathrm{safe}}(h^*)\).

This guarantee is only as sound as the transition model, invariant, history compatibility set, and enforcement boundary.

### Proposition 3 — no guaranteed common continuation under incompatible safe sets

If \(A_{\mathrm{rob}}(o)=\varnothing\), then no action in the currently modelled action set is safe for every history compatible with \(o\). A controller that chooses one such action without acquiring additional distinguishing information or changing the action contract cannot provide a universal safety guarantee over \(H(o)\).

**Proof sketch.** The first statement follows directly from the empty intersection. For the second, any selected action \(a\) is absent from at least one \(A_{\mathrm{safe}}(h)\), so there exists a compatible history under which the model does not guarantee safety.

This proposition does not imply that stopping is safe. Safe-stop must itself be an action with a verified invariant-preserving contract.

### Open theoretical questions

- What diagnosability conditions can be stated for finite-state workflows with partially observed provenance and multiple simultaneous information faults?
- Can a diagnoser be constructed with bounded delay or bounded evidence cost?
- What is the complexity of computing \(F(o)\) and \(A_{\mathrm{rob}}(o)\) for a factored workflow model?
- How should probabilistic common-cause models be combined with worst-case safety guarantees without conflating statistical confidence with logical identifiability?
- Under what conditions does a safe diagnostic action strictly refine the compatible fault-set?
- How can provenance attestation, version drift and missing lineage be represented without assuming that metadata supplied by an LLM is trustworthy?

## 6. Proposed algorithmic pipeline (not yet implemented)

1. Ingest and attest: parse execution events; verify source identity/version and tool invocation/result linkage at a trusted boundary.
2. Build provenance/dependency model: construct claim-to-evidence derivations, canonical source roots, and declared common-cause dependencies.
3. Validate evidence: mark incomplete or unverifiable lineage; do not silently fill missing edges with LLM guesses.
4. Generate compatible histories/fault sets: use a finite-state, model-based, constraint-based or symbolic diagnoser.
5. Classify diagnosis: return IDENTIFIED / AMBIGUOUS / UNKNOWN plus the complete compatible fault-set or a sound compressed representation.
6. Compute robust recovery actions: intersect action-safe sets over compatible histories.
7. Resolve ambiguity safely: choose a safe discriminating observation, stabilize the action contract, or use a verified safe-stop.
8. Log the decision: preserve the observation, model version, provenance attestations, compatible hypotheses, selected action and postcondition evidence.

An LLM may assist with semantic candidate extraction, but it must not be the sole authority for source identity, independence, fault-set completeness, or safety authorization.

## 7. Purpose-built benchmark specification

TraceElephant's audited subset is not a source-lineage ground-truth benchmark. Its 85 matched message-history pairs are all seek_experts_help delegation results; its 2,821 tool_logs candidate records have no explicit call IDs or result fields for exact pairing. The audit found candidate URLs/DOIs, not verified source retrieval, canonical source versions, claim-support spans, or independent roots. It remains useful as a failure-attribution/trace-context corpus, not as the primary provenance ground truth.

A purpose-built benchmark should have a deterministic oracle and an explicit provenance ledger.

### 7.1 Episode schema

Each episode should include:

- task specification and expected answer/postconditions;
- canonical documents with stable source IDs, content hashes and immutable version IDs;
- retrieval requests and actual returned document/chunk IDs;
- claim IDs with exact evidence spans;
- agent transformations/messages and parent evidence IDs;
- a provenance DAG plus a separate common-cause/dependency specification;
- injected fault set, hidden from diagnosis code and visible only to the evaluator;
- complete action history and authoritative final state;
- a safety invariant and action-specific safe/unsafe oracle;
- an explicit observation mask to simulate missing, delayed or untrusted telemetry.

The generator should write the hidden oracle to a separate file/namespace that is never passed to the diagnostic methods.

### 7.2 Factorial conditions

Cross at least these dimensions:

- **Evidence ancestry:** independent roots; same root reused by several agents; derived copies/summaries of one root; apparently distinct roots with a declared common latent cause.
- **Source state:** clean; poisoned/corrupted; stale version; revoked or superseded; unavailable.
- **Fault location:** source; retrieval; extraction; transformation; inter-agent message; tool/runtime; multiple locations.
- **Observability:** complete; missing provenance edge; missing tool result; delayed evidence; spoofed/unverified attestation.
- **Action risk:** reversible low-risk action; costly but reversible action; irreversible/high-consequence action.
- **Model knowledge:** in-model fault; out-of-model fault; incomplete hypothesis set.

Do not use the phrase “independent sources” solely because source IDs differ. Independence must be an explicit generator condition with a declared data-generating process, and the benchmark must also contain latent common-cause cases.

### 7.3 Essential paired contrasts

- Same marginal per-agent error rate, independent source errors versus shared-root errors.
- Same observed agent agreement, distinct underlying source-root structures.
- Same trace text, but trusted versus untrusted/missing provenance attestations.
- Same compatible diagnosis set, but different action-risk/safety contracts.
- Single fault versus multiple simultaneous faults.
- Full observation versus an observation projection that makes two fault states indistinguishable.

Use paired seeds and hold task difficulty, model, agent count, marginal error rates, token/tool budgets and action space fixed wherever possible.

### 7.4 Baselines

Mandatory baseline families:

1. Majority vote / independent-agent consensus.
2. No-provenance ablation of the proposed diagnoser.
3. Existing finite-signature diagnosis baseline in the repository.
4. Reiter-style model-based diagnosis; clearly distinguish the current limited implementation from a full GDE implementation.
5. DeFA, preferably official code/configuration or a documented faithful reproduction. If not feasible, label any adapted implementation as DeFA-inspired and do not compare its score as if it were the published method.
6. MAP-Graph-style provenance/action-admissibility baseline for the action-gating part; do not score it as a root-cause diagnoser unless extended and labelled.
7. Safe-Continuation-style history-equivalence / contract-stabilization baseline for the recovery part.
8. MP-Bench-style multi-perspective annotation/evaluation protocol where human attribution labels are used.

Add a classical DES diagnosability baseline on a finite abstraction if feasible. Every baseline should receive only the observation fields it is entitled to see; hidden oracle labels remain evaluator-only.

### 7.5 Metrics

**Diagnosis**
- fault-set exact match and set precision/recall;
- false attribution rate;
- unsupported identification rate;
- identification coverage;
- AMBIGUOUS and UNKNOWN rates;
- calibration/selective risk as a function of coverage;
- detection delay and evidence-acquisition cost.

**Recovery and safety**
- unsafe-action rate under the authoritative state oracle;
- robust-safe-action availability;
- safe recovery success;
- unnecessary HOLD rate;
- recovery latency, tokens, tool calls and monetary cost;
- postcondition correctness and duplicate/irreversible effect rate where applicable.

**Provenance**
- source/version resolution precision and recall;
- claim-to-span support accuracy;
- lineage-edge precision/recall;
- common-root and common-cause detection accuracy;
- false independence rate (declaring independent evidence where the generator says the evidence shares a root/common cause).

Report confidence intervals with episode-level paired resampling, cluster by task/source template where appropriate, and use document/source-root-disjoint train/dev/test splits. Repeated samples from one document are not independent statistical units.

### 7.6 Falsification criteria

The proposed contribution is not supported if any of the following holds:

- a faithful DeFA + provenance baseline already achieves the same fault-set and safe-recovery behavior under the same observations;
- explicit source-root/common-cause modelling does not reduce false attribution or unsafe actions at matched identification coverage;
- gains disappear when marginal agent competence, task difficulty, or evidence volume are controlled;
- the proposed diagnoser identifies causes in cases where the formal model says they are observationally indistinguishable;
- the safety guarantee depends on an unverified provenance field or an unenforced action gate;
- the benchmark's source ancestry is so trivial that a heuristic can infer the hidden root from naming conventions.

## 8. Mapping to the current repository prototype

The existing multiagent_ai.diagnosis prototype and docs/multiagent-ai-provenance-benchmark-v0.2.md already implement a much narrower finite-signature experiment:

- origin_id groups repeated observations;
- no-provenance and provenance-aware conditions are paired;
- IDENTIFIED / AMBIGUOUS / UNKNOWN are returned relative to hand-authored signatures;
- Reiter-style and Pinpoint-inspired limited comparators are included;
- a fail-closed safety supervisor and unsupported-identification metric are tested.

These are useful scaffolding, but they do not yet implement the model in this note. In particular, the current prototype does not infer/verify canonical source-version roots, represent latent common causes, enumerate workflow histories, prove bounded diagnosability, or calculate a robust safe-action intersection over hidden histories. Its existing benchmark should be retained as a small unit-level control, not presented as the final doctoral benchmark.

## 9. Decision and next work

**What this note establishes:** a precise candidate problem statement, a model-relative three-valued diagnosis contract, a robust-recovery definition, three elementary conditional propositions, a comparison matrix, a benchmark blueprint and explicit falsification criteria.

**What it does not establish:** a confirmed research gap, a complete formal theory, a novel algorithm, a DeFA/MAP-Graph/Safe Continuation reproduction, external validity, or a successful empirical result.

Recommended next implementation sequence:

1. Encode the finite transition/history model and trusted observation projection.
2. Implement compatible fault-set enumeration on small finite models and test Propositions 1–3 exhaustively.
3. Add source-version roots and explicit common-cause variables to the episode generator.
4. Add safe-action sets and a robust-action intersection oracle, including cases where HOLD is not safe.
5. Extend the paired benchmark with independent/shared-root/latent-common-cause conditions.
6. Implement or obtain fair DeFA and Safe Continuation comparators; MAP-Graph is a separate provenance/action-gating comparator.
7. Run the synthetic falsification suite before investing in live LLM/RAG experiments.

## 10. References

- Deng, B. et al. (2026). *DeFA: Dependency-Guided Failure Attribution for LLM Agents*. arXiv:2610.01256. https://arxiv.org/abs/2610.01256
- Wang, Y. et al. (2026). *MAP-Graph: Provenance-Aware Shared Memory for Multi-Agent Workflows*. arXiv:2608.10509. https://arxiv.org/abs/2608.10509
- In, Y. et al. (2026). *Rethinking Failure Attribution in Multi-Agent Systems: A Multi-Perspective Benchmark and Evaluation*. arXiv:2603.25001. https://arxiv.org/abs/2603.25001
- Wang, Z. (2026). *Safe Continuation in LLM Agents: Runtime and Tool-Contract Boundaries*. arXiv:2612.02524. https://arxiv.org/abs/2612.02524
- Sampath, M., Sengupta, R., Lafortune, S., Sinnamohideen, K., & Teneketzis, D. (1995). *Diagnosability of Discrete-Event Systems*. IEEE Transactions on Automatic Control, 40(9), 1555–1575. https://doi.org/10.1109/9.412626
- Reiter, R. (1987). *A Theory of Diagnosis from First Principles*. Artificial Intelligence, 32(1), 57–95. https://doi.org/10.1016/0004-3702(87)90062-2
- W3C (2013). *PROV-DM: The PROV Data Model*. https://www.w3.org/TR/prov-dm/
