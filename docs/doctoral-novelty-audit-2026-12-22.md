# Doctoral novelty audit and TraceElephant provenance triage

**Date:** 2026-12-22  
**Status:** Preliminary research note; not a claim that the research gap is confirmed.

## 1. Executive conclusion

The broad formulation “provenance-aware diagnosis and safe reconfiguration of LLM multi-agent workflows” is not novel by itself. Recent work already covers substantial parts of that combination:

- dependency-graph-based failure attribution (DeFA);
- provenance graphs, ancestry propagation, and action-risk gates (MAP-Graph);
- multi-perspective/ambiguous failure attribution (MP-Bench);
- formal operational ambiguity and safe continuation at runtime/tool-contract boundaries (Safe Continuation);
- a broad evidence-tracing and execution-provenance research map (From Agent Traces to Trust).

A defensible thesis contribution, if a systematic review confirms it, may lie in the formal intersection: diagnosing information faults when multiple agents' evidence shares correlated or common source ancestry, explicitly determining which fault hypotheses are observationally distinguishable, and selecting a safe recovery action from the set of diagnoses still consistent with the trace. This is a narrower hypothesis, not a confirmed gap.

## 2. TraceElephant audit: what the data actually supports

The latest audit workflow is run 50382688221, commit 85b5a38056da68dce672d409bb7c40c5c457551b. Its artifact contains the audit JSON, annotation template CSV, and review packet.

### 2.1 Structural observations

- 220 annotated failed traces; all 220 have mistake_agent and mistake_step labels.
- 5,960 step records; all have normalized input and output context.
- 2,414 steps contain tool_logs.
- The tool-log extractor found 2,821 candidate records. All 2,821 contain argument-like fields; zero expose an explicit call ID, zero expose a result field, and zero exact argument/result pairs can be linked.
- Message-history linkage found 1,519 distinct tool-call IDs, 85 tool-result messages with explicit tool_call_id, and 85 exact invocation/result matches. All 85 matched invocations are seek_experts_help.
- 1,434 call IDs have no matching role=tool result in the exposed message histories. This does not prove that no result exists elsewhere in the trace.
- In the 85 matched results, 45 contain at least one URL string and 2 contain a DOI-like string (4 DOI-like occurrences in total). These are textual candidates, not verified retrieval records.
- The 50 unmatched-call sample in the review packet contains 39 str_replace_editor and 11 bash calls. They are not direct source-retrieval evidence.

### 2.2 Interpretation

The review packet contains 135 candidates (85 matched invocation/result pairs plus 50 unmatched calls). It is useful for a first-pass trace review, but it does not establish:

- that a URL was actually fetched by the recorded tool;
- canonical document identity or immutable document version/snapshot;
- an evidence span supporting a specific claim;
- derivation ancestry between claims or documents;
- source-root equivalence or statistical independence.

The 85 matched records are delegation results from seek_experts_help, not direct browser/retrieval events. A URL embedded in a natural-language delegation result is not proof of a retrieval event. The tool-log records provide no call/result linkage.

**Dataset decision:** TraceElephant remains useful for failure-attribution evaluation and trace-context analysis, but the audited subset is not a suitable primary ground-truth dataset for source-lineage or correlated-evidence diagnosis. Do not report provenance-aware diagnosis accuracy on these 220 traces without new, independently validated source-root annotations. A purpose-built benchmark with known source roots, versions, claim links, and injected correlations is required.

### 2.3 First-pass triage file

A provisional AI triage CSV was generated for all 135 packet records. It explicitly marks source retrieval as unverified, source/version and claim links as unresolved, and independence as unknown. It is not human annotation and must not be used as ground truth.

## 3. Literature comparison

### 3.1 DeFA — very close to the diagnosis component

Deng et al., “DeFA: Dependency-Guided Failure Attribution for LLM Agents”, arXiv:2610.01256 (2026).

DeFA:
- builds an event dependency graph from protocol relations and semantic dependencies;
- identifies suspicious events;
- traces upstream sources and downstream effects in a failure-propagation graph;
- uses an LLM adjudicator to select the decisive error step, responsible agent, and error category;
- tests whether correcting a candidate step could make the execution succeed.

Its results include exact-step accuracy of 52.7% on Who&When and 80.3% on the selected 300-trajectory Who&When Pro text subset with GLM-5.2. The paper's own ablation shows that propagation edges matter even when the candidate set is held fixed.

**Overlap:** graph-based tracing of upstream information, downstream propagation, and root-cause attribution are already established. They cannot be claimed as the thesis novelty.

**Difference to investigate:** the paper's stated output is a decisive error step/agent/category. The reviewed method does not define a source-root equivalence model for correlated evidence, a formal diagnosability criterion over competing fault hypotheses, or a diagnosis-conditioned safety contract that must HOLD when remaining hypotheses require incompatible continuations. This is a reading of the current paper version, not a claim about every possible extension or related work.

### 3.2 MAP-Graph — very close to provenance plus action gating

Wang et al., “MAP-Graph: Provenance-Aware Shared Memory for Multi-Agent Workflows”, arXiv:2608.10509 (2026).

MAP-Graph already represents User, Agent, Tool, Resource, Message, Memory, Claim, and Action nodes; records derived_from, summarized_from, observed_from, verified_by, invalidated_by, and used_for_action relations; recursively evaluates ancestry; and applies action-risk-sensitive decisions such as Allow, Block, Reverify, Redact, or AskUser.

It evaluates 2,700 synthetic tasks per method across three domains. Its authors explicitly state limitations: templated synthetic tasks, simulated actions, one four-agent round, one temperature-zero run, and no proof that an allowed action is safe.

**Overlap:** a typed provenance graph, inherited ancestry, trust propagation, and a risk-sensitive gate are already present. The thesis cannot claim these components individually as new.

**Difference to investigate:** MAP-Graph is primarily a shared-memory admissibility and action-gating system. It does not formulate the root-cause diagnosability problem addressed by DeFA, nor does the reviewed paper establish a formal relation between correlated source roots, indistinguishable fault hypotheses, and a safe recovery policy. This is the most promising seam between MAP-Graph and DeFA, but it still needs a systematic comparison.

### 3.3 MP-Bench — ambiguity is not new by itself

In et al., “Rethinking Failure Attribution in Multi-Agent Systems: A Multi-Perspective Benchmark and Evaluation”, arXiv:2603.25001 (2026).

MP-Bench explicitly treats multiple plausible failure attributions as legitimate and evaluates multi-perspective labels. It contains 289 execution logs and triple expert annotations.

**Consequence:** the labels AMBIGUOUS/UNKNOWN or the observation that multiple steps can be plausible are not sufficient novelty. The thesis must distinguish epistemic/observational ambiguity caused by insufficient information and shared evidence ancestry from ordinary disagreement among annotators or multiple acceptable explanations.

### 3.4 Safe Continuation — safe action under observational ambiguity is not new by itself

Wang, “Safe Continuation in LLM Agents: Runtime and Tool-Contract Boundaries”, arXiv:2612.02524 (2026).

This work formalizes operational ambiguity: two execution histories can produce the same agent-visible observation while requiring incompatible safe continuations. It studies mechanisms that expose state distinctions or stabilize continuation semantics.

**Consequence:** a general theorem or slogan saying “if histories are indistinguishable, stop” is not sufficient. The thesis must specialize the formal problem to information faults and provenance: what hidden source-root/fault states are indistinguishable, what evidence would separate them, and how source-aware diagnosis changes the safe recovery set.

### 3.5 Provenance is already a broad, active research area

Wang et al., “From Agent Traces to Trust: A Survey of Evidence Tracing and Execution Provenance in LLM Agents”, arXiv:2606.04990 (2026), organizes provenance representation, evidence attribution, tool-use provenance, runtime guardrails, memory lineage, observability, and failure diagnosis. It explicitly identifies realistic provenance benchmarks and recovery-oriented evaluation as open challenges.

Other nearby work includes:
- MemLineage (arXiv:2605.14421): cryptographic provenance, derivation DAGs, and lineage-guided action enforcement;
- AgentTrails (arXiv:2607.18816): provenance graphs from tool calls and artifacts;
- Agent-Sentry (arXiv:2603.22868): execution provenance to bound tool behavior;
- Governed Shared Memory (arXiv:2606.24535): provenance tracking, temporal supersession, and policy-governed propagation.

**Consequence:** “provenance for LLM agents” is far too broad to be a doctoral novelty claim.

## 4. Revised candidate research problem

A more defensible working formulation is:

**Formal Diagnosability and Safe Recovery of LLM Multi-Agent Workflows under Correlated Evidence Failures**

Possible Polish rendering:

**Formalna diagnozowalność i bezpieczne odzyskiwanie działania wieloagentowych workflow LLM w warunkach skorelowanych błędów informacyjnych.**

The provenance graph is retained as a necessary model component, not presented as the main novelty.

### Candidate research question

Given an execution trace, a provenance graph, and a set of possible information-fault hypotheses, can a system determine which hypotheses are distinguishable from the available observations, and select a recovery action that is safe for every hypothesis still consistent with those observations?

### Candidate formal ingredients

1. **Evidence roots:** canonical source identities and immutable versions/snapshots.
2. **Derivation:** claim, message, memory, and action nodes linked to the evidence roots they depend on.
3. **Correlation:** shared roots and, where needed, explicit latent/common-cause dependencies. Disjoint root sets alone do not prove statistical independence; that implication requires stated assumptions.
4. **Fault hypotheses:** e.g. corrupted source, stale version, retrieval error, transformation error, message propagation error, or multiple faults.
5. **Observation equivalence:** two fault hypotheses are indistinguishable when they induce the same observable trace/provenance projection under the defined observation model.
6. **Diagnosis result:** IDENTIFIED, AMBIGUOUS, or UNKNOWN, with the compatible hypothesis set and evidence supporting the result.
7. **Safe recovery set:** the actions safe under each compatible hypothesis. If no common safe continuation exists, the controller must HOLD, request a discriminating observation, or use a recovery action safe across all remaining hypotheses.

### Candidate core contribution

A **provenance-constrained diagnosability and recovery model** that connects:
- source-root correlation;
- distinguishability of information-fault hypotheses;
- diagnosis confidence/coverage and false attribution;
- safe recovery under the set of still-possible causes.

This is a candidate contribution only. The systematic review must still check whether an existing method already provides this complete formal combination.

## 5. Required next research steps

1. Expand the literature matrix to include DeFA, MAP-Graph, MP-Bench, Safe Continuation, MemLineage, Agent-Sentry, AgentTrails, Governed Shared Memory, and the provenance survey.
2. Extract each paper's formal problem, state/graph model, observability assumptions, fault model, output contract, recovery actions, benchmark, and guarantees.
3. Build a controlled synthetic benchmark with canonical source IDs and versions, claim-to-evidence links, explicit shared ancestry, independent and correlated source conditions, and injected single/multiple faults.
4. Define and prove the observation-equivalence and safe-recovery properties before implementing an LLM-based adjudicator.
5. Use TraceElephant only as a secondary external trace benchmark unless additional provenance evidence can be independently recovered and double-annotated.
6. Obtain a second human annotator and adjudicate disagreements before calling any provenance labels ground truth.

## 6. Claims that must not yet appear in the proposal

Do not claim:
- that provenance graphs for LLM agents are new;
- that tracing upstream/downstream error dependencies is new;
- that safe action gating based on provenance is new;
- that ambiguity-aware failure attribution is new;
- that TraceElephant currently supplies verified source lineage;
- that the research gap has been confirmed.

The current defensible statement is: **the literature contains strong adjacent solutions, but a specific intersection involving formal source-root-aware diagnosability under correlated evidence and diagnosis-conditioned safe recovery remains a hypothesis worth testing.**
