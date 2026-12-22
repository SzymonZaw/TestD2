# RAG uncertainty isolation policy comparison v1

## Purpose

This deterministic benchmark compares three runtime policies for handling retrieved evidence whose provenance is unknown, invalid, or incomplete:

1. **global_hold** — stop if any retrieved evidence item has uncertain/invalid provenance.
2. **source_isolation** — discard directly uncertain items and continue if a trusted supporting item remains.
3. **dependency_aware_hold** — continue only if at least one trusted supporting item has a complete visible ancestry containing no uncertain or invalid node.

The benchmark is synthetic and does not call an LLM, retriever, or external registry.

## Scenarios

Eight hand-authored scenarios cover:
- irrelevant uncertain retrieval alongside a clean sufficient source;
- uncertain evidence as the sole support;
- a trusted-looking derived item with an invalid ancestor;
- two apparent sources with a visible shared invalid ancestor;
- distinct visible roots with a latent common cause omitted from the observed graph;
- clean supporting evidence;
- an unrelated invalid retrieval;
- incomplete lineage for the only supporting item.

The evaluator has access to the latent-common-cause label only to score the episode. Policies do not receive it. This is deliberate: the hidden-common-cause scenario tests the limit of policies that reason only over observed provenance.

## Metrics

For each policy the CLI reports:
- **coverage** — fraction of cases in which the policy continues;
- **safe coverage** — fraction of all cases with an oracle-safe continuation;
- **unsafe continuations** — continuations with wrong answer support, invalid/incomplete visible ancestry, or a latent common cause;
- **false abstentions** — HOLD decisions despite an available oracle-safe support path;
- abstentions and unsafe-continuation rates.

The oracle evaluates evidence ancestry and fixture answer labels. It does not evaluate natural-language semantic correctness.

## Interpretation

The expected qualitative trade-off is that global_hold can abstain on irrelevant uncertain retrievals, while source_isolation may continue despite a trusted-looking derived item whose ancestor is invalid. dependency_aware_hold can detect that visible dependency, but cannot infer a latent common cause that is absent from the observed graph.

Do not interpret distinct source IDs as evidence of statistical independence. A complete provenance graph is an assumption that must itself be justified; the hidden-common-cause scenario intentionally violates that assumption.

## Reproduction

```powershell
python -m unittest discover -s tests -p "test_uncertainty_isolation_benchmark.py" -v
python -m multiagent_ai.uncertainty_isolation_benchmark --output results/rag-uncertainty-isolation-v1.json
```

## Limitations

- Eight deterministic fixtures are not a representative sample and provide no statistical safety guarantee.
- The scenarios are manually constructed rather than extracted from real RAG traces.
- The oracle knows latent common causes that the policies cannot observe; this is a stress test, not an implementable detector.
- Evidence correctness is fixture-labelled, not human-adjudicated or measured on natural-language tasks.
- The benchmark evaluates policy logic, not production latency, retrieval quality, model behavior, or organizational trust infrastructure.
