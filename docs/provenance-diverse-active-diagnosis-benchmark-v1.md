# Provenance-diverse active diagnosis benchmark v1

**Status:** synthetic benchmark protocol. No real LLM, RAG retriever, external tool, or recovery action is executed.

## Question

Can active diagnosis obtain more correct fault-set identifications than conservative correlation-aware abstention by deliberately acquiring evidence from distinct provenance roots, while controlling false attribution and unsafe probes?

## Compared policies

1. **Minimax:** one evidence channel per query; selects a declared-safe query minimizing the largest remaining hypothesis partition.
2. **Nominal two-channel:** uses two channels and a validation certificate; accepts only agreement, but does not model shared source ancestry or global common causes.
3. **Correlation-aware:** two channels; applies a bound for global shocks and within-root correlation, then abstains if the bound exceeds the risk budget.
4. **Provenance-diverse:** requires two pairwise distinct source-root groups, does not reuse either group in later queries, and accepts only unanimous two-channel observations. If channels disagree, it preserves the current hypothesis set and tries a fresh probe using unused roots rather than treating disagreement as a fault diagnosis. It uses an explicit bound for a global common cause, independent within-root shocks, channel noise, and validator errors.
5. **Oracle:** privileged upper bound; knows the actual fault world and realized latent shocks, and queries only when all selected channels are clean and the query is truly safe.

## Generator

Each episode contains 6–9 candidate worlds with distinct multi-fault sets, partial passive observations, fourteen candidate probes, and eight provenance-root groups. 

Each probe:
- has a categorical outcome for every world;
- has a true-safe set, an imperfect declared-safe set, and an independently generated validation certificate;
- uses three evidence channels with explicit root-group IDs drawn from an 8-root pool;
- has a per-channel acquisition cost of 0.5 units.

Errors are generated at three levels:
- global episode shock, shared by every root group;
- within-root shock, shared by channels that reuse the same root group and across probes from that root;
- independent channel noise.

A validator common shock can certify every world as safe. The provenance-diverse policy does not infer independence from different labels alone: in this generator, root groups are independent conditional on the global shock by construction. A real system would need to validate this causal assumption.

## Risk gates

For two channels from the same root, a shared root shock contributes at most (q_g+2\epsilon_c); for distinct roots, the joint local-error term is bounded by ((q_g+\epsilon_c)^2). Both policies union-bound the per-query local-error event across up to (m+1) adaptive queries:
[
B_2 = q_v + N(m+1)\epsilon_v + q_0 + (m+1)q_g^{(2)}.
]
Here (q_g^{(2)}) is (q_g+2\epsilon_c) for a same-root pair, or ((q_g+\epsilon_c)^2) for distinct roots. The global common-cause event is counted once because it is episode-wide. Correlation-aware may use a same-root pair and may reuse roots across queries; provenance-diverse requires distinct roots and never reuses either root in later queries. The union bound does not assume independence across queries.

Here (q_v) is the validator common-shock bound, (N) the current candidate count, (m) the number of already executed probes, (\epsilon_v) the per-world validator flip bound, (q_0) the global common-shock bound, (q_g) the within-root shock bound, and (\epsilon_c) the per-channel noise bound. The gate requires (B\leq\delta).

These are generator-specific union bounds. They are only as credible as the supplied upper bounds and conditional-independence assumptions. They do not prove safety under arbitrary latent dependence.

## Factorial design

- Global common-cause rates: 0%, 1%, 3%, 5%.
- Within-root common-shock rates: 5%, 15%.
- 5 seeds × 100 episodes per cell = 500 episodes per cell.
- Eight cells, 4,000 total episodes.
- Shared worlds and realized observations across policy comparisons.
- Equal total acquisition budget: 12 units; cost is 0.5 per evidence channel.
- Risk budget: 5%.

Reported metrics:
- exact fault-set identification and coverage;
- false identification, including conditional false-identification rate;
- unsafe-probe episode rate;
- UNKNOWN rate;
- mean acquisition cost and query count;
- remaining hypotheses;
- maximum reported risk bound and budget exceedances.

## Interpretation and limitations

- The oracle is not deployable and is not an ordinary baseline.
- The provenance-diverse policy uses two channels per query, so it pays more per query than the one-channel minimax baseline but the same per-query channel cost as nominal and correlation-aware policies. All methods share the same total cost budget; also inspect results by realized cost rather than comparing raw query counts.
- The generator's root groups are conditionally independent given the global shock. Real provenance diversity may still share hidden dependencies (publisher, upstream database, model, retrieval index, copied document, or common transformation).
- A provenance label or different tool name does not prove statistical independence.
- A zero observed false-identification count is not a zero true risk; report finite-sample confidence intervals.
- The policy receives generator rates as bounds. Learning conservative bounds from held-out data under distribution shift remains an open problem.
- The benchmark tests diagnosis only; it does not execute downstream recovery actions.
- This experiment alone cannot establish a research gap or validate performance on real LLM-based workflows.

## Falsification criteria

The proposed approach is weakened if:
- it does not improve correct identification over correlation-aware abstention at comparable realized acquisition cost;
- its false-attribution or unsafe-probe rate rises above its declared risk envelope;
- it loses its advantage when modest global common-cause rates are introduced;
- apparent source diversity does not correspond to verified independent provenance in a real instrumented workflow.
