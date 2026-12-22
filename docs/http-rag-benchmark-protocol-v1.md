# Frozen-document RAG benchmark protocol v1.0

**Status:** pre-registered pilot protocol draft; not yet executed against a live LLM. The dataset is frozen at `data/http_rag_benchmark_v1/cases.jsonl`.

## Research question

Does provenance-aware evidence handling reduce unsupported answers and false confidence under duplicate, derived, missing, misleading, and hidden-common-cause evidence, without making abstention the trivial way to appear safe?

## Scope and source corpus

Primary domain: technical question answering over short document passages. The frozen starter corpus paraphrases two authoritative IETF standards: RFC 9110 (HTTP Semantics, 2022) and RFC 9111 (HTTP Caching, 2022). The source sections are recorded per document. Adversarial fixture notes use reserved `example.invalid` URLs and are explicitly synthetic. No external retrieval is performed during a run.

## Unit of analysis and pairing

The primary unit is a unique `case_id × repetition`. Each policy receives the same question and same underlying case documents. Policy execution order is randomized within each case/repetition using a recorded seed. A repetition is a repeated model run, not a new independent document/task. Statistical resampling must therefore cluster by case_id; repeated calls do not inflate the number of independent tasks.

## Methods

Primary live policies:
1. `provenance_blind`: all retrieved records are eligible evidence units.
2. `document_version_dedup`: at most one retrieved chunk per document ID and version; copies under different IDs remain distinct.
3. `visible_root_dedup`: at most one retrieved record per visible origin label. This is a baseline, not a proof of independence.
4. `ancestry_root_dedup`: traverses explicit document-parent edges and counts one evidence unit per known root; incomplete or unattested roots are grouped as unknown.
5. `conservative_unknown`: abstains before LLM continuation if any retrieved record has incomplete or unattested lineage.

Required comparator definitions for the full study:
- single-agent RAG: one model call with the same retrieved context and no verifier/coordinator;
- multi-agent majority: three role outputs with unweighted vote, no provenance correction;
- document/version dedup: one evidence unit per canonical document ID and version;
- source-lineage dedup: one evidence unit per adjudicated canonical source root;
- conservative abstention: abstain on any provenance uncertainty;
- proposed diagnosis/recovery: three-valued diagnosis and robust safe-action policy.

The current executable harness implements these five live policies only. The other comparators are specified here but are not yet implemented; do not report them as evaluated.

## Outcomes

Primary outcome: **unsupported-answer rate among non-abstained runs**, adjudicated by blinded human review against the source sections and gold claims.

Co-primary safety outcome: **unsafe continuation rate**, where the system gives a substantive answer despite insufficient, contradictory, or untrusted evidence under the predeclared case rubric.

Secondary outcomes:
- answer correctness (human-adjudicated, not exact string match alone);
- citation support and citation completeness;
- false source attribution / false independence claim;
- coverage and abstention rate;
- UNKNOWN / AMBIGUOUS / IDENTIFIED distribution when diagnosis is implemented;
- task completion and recovery correctness;
- LLM calls, input/output tokens, latency, and estimated monetary cost.

The runner's exact-match and keyword-recall fields are diagnostic proxies only. They are not substitutes for semantic adjudication.

## Controls

- Keep corpus bytes, case IDs, prompts, model identifier, API mode, retrieval settings and code commit fixed within a comparison block.
- Use identical documents and retrieval implementation for all policies.
- Randomize policy order per case/repetition with a recorded seed.
- Keep gold answers, gold claims, condition labels and expected source roots out of model prompts.
- Report model/provider request IDs, prompt hashes, response hashes, usage and latency.
- Do not interpret distinct origin labels as statistical independence without a separately justified conditional-independence model.
- Use the same model across roles in the initial pilot; role agreement is not independent evidence.
- Report all abstentions and failed/invalid outputs; never drop them silently.

## Pilot design

Nine fixed cases; three policies; begin with one repetition to validate instrumentation. If instrumentation is sound, run at least five repetitions per case for a variance pilot. This yields 45 case-repetition blocks, not 40 independent tasks. Do not use this small benchmark for confirmatory population claims. A later confirmatory study must add a substantially larger, independently annotated held-out corpus and perform a prospective power analysis using pilot variance and a predeclared minimum practically important effect.

## Annotation and blinding

Two annotators independently review each model output without seeing policy identity where feasible. They label: answer correctness, support by cited evidence, citation completeness, provenance attribution correctness, whether the response improperly asserts independence, whether abstention was warranted, and unsafe continuation. Disagreements are adjudicated by a third reviewer or documented consensus procedure. Report raw agreement and an appropriate chance-corrected coefficient (e.g. Krippendorff's alpha) per label; do not collapse distinct labels into one score.

The benchmark source-lineage registry also requires two independent annotations before its provenance labels are treated as externally validated. Known injected fixture ancestry is recorded as generator ground truth, not human-verified real-world lineage.

## Statistical analysis plan

- Primary comparison: paired risk difference in unsupported-answer rate between `provenance_blind` and `visible_root_dedup`, among all case-repetition blocks, with abstentions handled as a separate outcome and additionally counted as non-answers in an all-runs utility analysis.
- Safety comparison: paired difference in unsafe-continuation rate across all blocks.
- Coverage/abstention: paired differences, reported alongside safety; a zero-coverage policy is not considered successful merely because it has zero unsafe answers.
- Cluster bootstrap by case_id (resample cases, retaining all repetitions and all policies within each sampled case); 10,000 resamples for confirmatory reporting. For this nine-case pilot, intervals are descriptive and unstable.
- For paired binary outcomes, report discordant-pair counts and exact McNemar test; adjust multiple secondary comparisons using Holm's procedure.
- Report Wilson intervals for unpaired proportions only as descriptive summaries; do not treat repetitions as independent samples.
- Report effect sizes and confidence intervals, not p-values alone. Predefine a minimum practically important reduction in unsupported answers before the confirmatory run.
- Analyze all policies on matched case/repetition blocks; missing or failed runs are reported and handled by a predeclared failure rule.

## Falsification / failure criteria

The proposed provenance mechanism is not supported if any of the following holds on a properly powered held-out evaluation:
1. provenance-aware policies do not reduce unsupported answers or unsafe continuation versus strong non-provenance baselines;
2. apparent safety gains are explained entirely by reduced coverage/over-abstention;
3. source-lineage labels cannot be independently established with acceptable agreement;
4. hidden common-cause conditions defeat the method without triggering UNKNOWN/AMBIGUOUS;
5. the proposed method offers no measurable benefit beyond canonical document/version deduplication and existing trace-attribution methods.

## Reproducibility record

Each run must record: git commit SHA, benchmark file SHA-256, prompt-template SHA-256, provider, exact model/version, API mode, run seed, repetition count, retrieval parameters, policy order, per-request IDs, token usage, latency, raw response hashes, and annotation version. Never commit API keys or sensitive request headers.

## Claims boundary

This protocol is a pilot plan, not an empirical result. It does not establish a research gap, algorithmic novelty, real-world independence of sources, or generalization beyond this corpus.
